"""
ScriptLab RAG Engine
=====================
TF-IDF lexical retrieval + Groq semantic re-ranking for document Q&A.
Three-stage pipeline: retrieve -> rerank -> cite.
"""

import re
import math
import json
import time
import logging
from typing import Optional
from django.db.models import QuerySet

logger = logging.getLogger(__name__)

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "up", "is", "it", "its", "be", "was", "are",
    "were", "been", "has", "have", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "this", "that", "these",
    "those", "i", "you", "he", "she", "we", "they", "my", "your", "his", "her",
    "not", "no", "if", "as", "so", "than", "then", "when", "where", "who",
    "what", "how", "all", "any", "each", "more", "also", "just", "about",
}


def _stem(word: str) -> str:
    """Basic suffix stemmer. Strips -ing, -ed, -s suffixes."""
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _tokenize(text: str) -> list:
    """Lowercase, remove punctuation, remove stopwords, apply basic stemming."""
    words = re.findall(r"[a-zA-Z]+", text.lower())
    return [_stem(w) for w in words if w not in STOPWORDS and len(w) > 2]


def _extract_bigrams(tokens: list) -> list:
    """Generates bigrams from token list."""
    return [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]


def build_tfidf_index(chunks) -> None:
    """
    Builds TF-IDF vectors across all chunks of a document.
    Stores results in DocumentChunk.tfidf_vector and .keyword_index.
    Uses bulk_update for efficiency.

    Algorithm:
    1. Tokenize each chunk with stemming and stopword removal
    2. Compute TF per chunk: count(term) / total_terms
    3. Compute IDF across corpus: log(N / df + 1) — smoothed
    4. TF-IDF = TF x IDF
    5. Include bigrams with 1.8x bonus score
    """
    from ai.models import DocumentChunk

    chunk_list = list(chunks)
    if not chunk_list:
        return

    # Tokenize all chunks
    tokenized = []
    for chunk in chunk_list:
        tokens = _tokenize(chunk.text)
        bigrams = _extract_bigrams(tokens)
        tokenized.append({"tokens": tokens, "bigrams": bigrams})

    N = len(chunk_list)

    # Document frequency: how many chunks contain each term
    df = {}
    for td in tokenized:
        seen = set(td["tokens"]) | set(td["bigrams"])
        for term in seen:
            df[term] = df.get(term, 0) + 1

    # Build TF-IDF per chunk
    for i, chunk in enumerate(chunk_list):
        tokens = tokenized[i]["tokens"]
        bigrams = tokenized[i]["bigrams"]

        if not tokens:
            chunk.tfidf_vector = {}
            chunk.keyword_index = []
            continue

        total_terms = len(tokens)
        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        for t in tf:
            tf[t] /= total_terms

        tfidf = {}
        for term, tf_score in tf.items():
            idf = math.log(N / (df.get(term, 0) + 1))
            tfidf[term] = round(tf_score * idf, 4)

        # Add bigrams with 1.8x bonus
        for bg in bigrams:
            if bg in df:
                t1, t2 = bg.split("_", 1)
                avg_tfidf = (tfidf.get(t1, 0) + tfidf.get(t2, 0)) / 2
                tfidf[bg] = round(avg_tfidf * 1.8, 4)

        # Top 30 terms by TF-IDF score
        top_terms = sorted(tfidf.items(), key=lambda x: x[1], reverse=True)[:30]
        chunk.tfidf_vector = dict(top_terms)
        chunk.keyword_index = [term for term, _ in top_terms]

    from ai.models import DocumentChunk as DC
    DC.objects.bulk_update(chunk_list, ["tfidf_vector", "keyword_index"])
    logger.info(f"TF-IDF index built for {N} chunks")


def retrieve_candidates(query: str, document, top_k: int = 8) -> list:
    """
    Fast lexical retrieval over a single document's chunks.
    Scores by TF-IDF match + bigram bonus + section title bonus.
    Returns top_k candidates sorted by score.
    """
    from ai.models import DocumentChunk

    query_tokens = _tokenize(query)
    query_bigrams = set(_extract_bigrams(query_tokens))
    query_token_set = set(query_tokens)

    chunks = DocumentChunk.objects.filter(document=document)
    scored = []

    for chunk in chunks:
        score = 0.0
        tfidf = chunk.tfidf_vector or {}
        section_lower = (chunk.section_title or "").lower()

        # Unigram score: sum TF-IDF for matching query terms
        for term in query_token_set:
            score += tfidf.get(term, 0)

        # Bigram bonus
        for bg in query_bigrams:
            if bg in tfidf:
                t1, t2 = bg.split("_", 1)
                avg = (tfidf.get(t1, 0) + tfidf.get(t2, 0)) / 2
                score += 2.0 * avg

        # Section title bonus
        for term in query_token_set:
            if term in section_lower:
                score += 0.5

        scored.append({
            "chunk_id": chunk.id,
            "text": chunk.text,
            "section_title": chunk.section_title,
            "tfidf_score": round(score, 4),
            "char_offset": chunk.char_offset,
        })

    # Sort by score, ensure at least 3 results
    scored.sort(key=lambda x: x["tfidf_score"], reverse=True)
    positive = [c for c in scored if c["tfidf_score"] > 0]

    if len(positive) < 3:
        # Include zero-score chunks to guarantee minimum context
        return scored[:top_k]
    return positive[:top_k]


def rerank_with_groq(query: str, candidates: list, top_k: int = 3) -> list:
    """
    Semantic re-ranking via Groq. Sends TF-IDF candidates for relevance judgment.
    Falls back to top-3 by TF-IDF score if Groq fails.
    Always returns exactly top_k chunks. Never crashes.
    """
    from ai.groq_client import GroqClient

    if not candidates:
        return []

    if len(candidates) <= top_k:
        return [
            {**c, "relevance_score": c["tfidf_score"], "rank": i + 1}
            for i, c in enumerate(candidates)
        ]

    groq = GroqClient()

    # Build candidate list for prompt
    candidate_lines = []
    for i, c in enumerate(candidates):
        section = c.get("section_title", "") or "Untitled"
        text_preview = c["text"][:300]
        candidate_lines.append(f"[{i}] (section: {section}): {text_preview}")

    candidates_text = "\n".join(candidate_lines)

    messages = [
        {
            "role": "system",
            "content": "You are a precise relevance judge for a screenplay writing assistant. Return ONLY valid JSON."
        },
        {
            "role": "user",
            "content": (
                f"Query: '{query}'\n\n"
                f"Candidate chunks:\n{candidates_text}\n\n"
                f"Task: Rank these chunks by semantic relevance to the query. "
                f"Consider: Does the chunk actually answer the query? Does it contain "
                f"the key concepts, even if different words are used?\n\n"
                f"Return JSON: {{\"ranked\": [2, 0, 4], \"confidence\": [0.95, 0.80, 0.60]}}\n"
                f"Only return the top {top_k} indices. No explanation."
            )
        }
    ]

    try:
        result = groq.call_json(messages, temperature=0.1)
        if result["success"] and "ranked" in result["parsed"]:
            ranked_indices = result["parsed"]["ranked"][:top_k]
            confidence = result["parsed"].get("confidence", [0.9] * top_k)
            reranked = []
            for rank, idx in enumerate(ranked_indices):
                if 0 <= idx < len(candidates):
                    c = candidates[idx]
                    reranked.append({
                        **c,
                        "relevance_score": confidence[rank] if rank < len(confidence) else 0.5,
                        "rank": rank + 1,
                    })
            if reranked:
                return reranked
    except Exception as e:
        logger.warning(f"Groq reranking failed: {e}")

    # Fallback: top-k by TF-IDF
    return [
        {**c, "relevance_score": c["tfidf_score"], "rank": i + 1}
        for i, c in enumerate(candidates[:top_k])
    ]


def assemble_cited_response(query: str, ranked_chunks: list, groq_answer: str) -> dict:
    """
    Pairs the Groq answer with source chunks that informed it.
    Injects inline [N] citation markers where answer references chunk content.
    Falls back to appending "Sources:" section if no inline matches found.
    """
    citations = []
    for chunk in ranked_chunks:
        citations.append({
            "rank": chunk.get("rank", 1),
            "section_title": chunk.get("section_title", ""),
            "chunk_excerpt": chunk["text"][:120],
            "chunk_id": chunk["chunk_id"],
            "relevance_score": round(chunk.get("relevance_score", 0.0), 3),
        })

    # Attempt inline citation injection
    answer_with_refs = groq_answer
    inline_injected = False
    sentences = re.split(r"(?<=[.!?])\s+", groq_answer)

    annotated_sentences = []
    used_refs = set()

    for sentence in sentences:
        sentence_lower = sentence.lower()
        matched_ref = None
        for chunk in ranked_chunks:
            chunk_words = set(_tokenize(chunk["text"]))
            sentence_words = set(_tokenize(sentence))
            overlap = len(chunk_words & sentence_words)
            if overlap >= 3 and chunk["rank"] not in used_refs:
                matched_ref = chunk["rank"]
                used_refs.add(chunk["rank"])
                break
        if matched_ref:
            annotated_sentences.append(f"{sentence} [{matched_ref}]")
            inline_injected = True
        else:
            annotated_sentences.append(sentence)

    if inline_injected:
        answer_with_refs = " ".join(annotated_sentences)
    else:
        # Append sources section
        if citations:
            sources_text = "\n\n---\n**Sources:**\n"
            for c in citations:
                sources_text += f"[{c['rank']}] {c['section_title'] or 'Document'}: \"{c['chunk_excerpt']}...\"\n"
            answer_with_refs = groq_answer + sources_text

    return {
        "answer": groq_answer,
        "citations": citations,
        "answer_with_inline_refs": answer_with_refs,
    }


def run_rag_query(query: str, document, session) -> dict:
    """
    Full three-stage RAG pipeline:
    1. TF-IDF lexical retrieval (top 8 candidates)
    2. Groq semantic re-ranking (top 3)
    3. Citation assembly

    Updates session.context_metadata with retrieval stats.
    Returns cited response dict.
    """
    from ai.groq_client import GroqClient

    start_time = time.time()

    # Stage 1: Lexical retrieval
    candidates = retrieve_candidates(query, document, top_k=8)

    # Stage 2: Semantic re-ranking
    ranked_chunks = rerank_with_groq(query, candidates, top_k=3)

    # Build RAG context for Groq
    rag_context = ""
    for chunk in ranked_chunks:
        section = chunk.get("section_title", "") or "Document"
        rag_context += f"\n[Section: {section}]\n{chunk['text']}\n"

    # Stage 3: Generate grounded answer
    groq = GroqClient()
    messages = [
        {
            "role": "system",
            "content": (
                "You are a screenplay development assistant for ScriptLab. "
                "Answer questions about screenplay content using only the provided document context. "
                "Be specific and cite section titles when relevant. "
                "If the context doesn't contain the answer, say so clearly."
            )
        },
        {
            "role": "user",
            "content": f"Document context (use these to answer, cite section titles):\n{rag_context}\n\n---\nQuestion: {query}"
        }
    ]

    result = groq.call_markdown(messages, temperature=0.3)
    groq_answer = result["content"] if result["success"] else "I couldn't retrieve a clear answer from the document context."

    # Assemble cited response
    cited = assemble_cited_response(query, ranked_chunks, groq_answer)

    # Update session metadata
    elapsed_ms = int((time.time() - start_time) * 1000)
    try:
        meta = session.context_metadata or {}
        meta.update({
            "chunks_retrieved": len(candidates),
            "chunks_used": len(ranked_chunks),
            "retrieval_scores": [c.get("relevance_score", 0) for c in ranked_chunks],
            "rag_latency_ms": elapsed_ms,
        })
        session.context_metadata = meta
        session.save(update_fields=["context_metadata"])
    except Exception as e:
        logger.warning(f"Session metadata update failed: {e}")

    return cited
