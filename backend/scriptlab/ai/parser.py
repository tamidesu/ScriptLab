"""
ScriptLab Document Parser
==========================
Unified parser interface for all document types.
Supports: PDF (PyMuPDF), DOCX (python-docx), plaintext, and URL fetching.
All strategies produce the same output shape: list of chunk dicts.
"""

import re
import logging
import requests
from html.parser import HTMLParser
from typing import Optional
from ai.models import Document

logger = logging.getLogger(__name__)

MAX_CHUNK_CHARS = 600
MIN_CHUNK_CHARS = 80


class _HTMLContentExtractor(HTMLParser):
    """Extracts readable text from HTML, ignoring nav/footer/scripts."""

    SKIP_TAGS = {"script", "style", "nav", "footer", "header", "aside", "noscript"}
    CONTENT_TAGS = {"article", "main", "p", "h1", "h2", "h3", "h4", "li"}

    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self._in_content = False
        self.texts = []
        self._current_tag = ""

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1
        if tag in self.CONTENT_TAGS:
            self._current_tag = tag

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._skip_depth == 0 and self._current_tag in self.CONTENT_TAGS:
            stripped = data.strip()
            if stripped:
                self.texts.append(stripped)

    def get_text(self) -> str:
        return "\n".join(self.texts)


class DocumentParser:
    """
    Unified parser interface for ScriptLab.
    Supports: PDF (PyMuPDF), DOCX (python-docx), plaintext, and URL fetching.

    All strategies produce the same output shape:
    list of dicts: {chunk_index, text, char_offset, section_title, token_estimate}

    Parser strategy selected automatically from document.source_type.
    """

    def parse(self, document: Document) -> list:
        """
        Entry point. Dispatches to correct parser based on source_type.
        Returns list of chunk dicts ready for bulk_create.
        """
        try:
            if document.source_type == "pdf" and document.file:
                return self._parse_pdf(document.file.path)
            elif document.source_type == "docx" and document.file:
                return self._parse_docx(document.file.path)
            elif document.source_type == "url" and document.source_url:
                return self._parse_url(document.source_url)
            elif document.source_type in ("text", "paste") and document.raw_text:
                return self._parse_text(document.raw_text)
            elif document.raw_text:
                return self._parse_text(document.raw_text)
            else:
                logger.warning(f"No parseable content for document {document.id}")
                return []
        except Exception as e:
            logger.error(f"Parse failed for document {document.id}: {e}")
            raise

    def _parse_pdf(self, file_path: str) -> list:
        """
        Parses PDF using PyMuPDF (fitz).
        Detects headings by font size, chunks at heading boundaries first,
        then splits oversized chunks at sentence boundaries.
        """
        try:
            import fitz  # PyMuPDF
        except ImportError:
            logger.error("PyMuPDF not installed. Cannot parse PDF.")
            return []

        doc = fitz.open(file_path)
        chunks = []
        current_section = ""
        current_text = ""
        char_offset = 0
        chunk_index = 0

        for page_num, page in enumerate(doc):
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span.get("text", "").strip()
                        if not text:
                            continue
                        font_size = span.get("size", 12)
                        # Headings: larger font (>14pt typically)
                        is_heading = font_size > 14 and len(text) < 120

                        if is_heading:
                            # Flush current chunk
                            if len(current_text) >= MIN_CHUNK_CHARS:
                                sub_chunks = self._split_at_sentence_boundary(current_text, MAX_CHUNK_CHARS)
                                for sc in sub_chunks:
                                    if len(sc) >= MIN_CHUNK_CHARS:
                                        chunks.append({
                                            "chunk_index": chunk_index,
                                            "text": sc.strip(),
                                            "char_offset": char_offset,
                                            "section_title": current_section,
                                            "token_estimate": len(sc.split()),
                                        })
                                        char_offset += len(sc)
                                        chunk_index += 1
                            current_section = text
                            current_text = ""
                        else:
                            current_text += " " + text

        # Flush remainder
        if len(current_text.strip()) >= MIN_CHUNK_CHARS:
            sub_chunks = self._split_at_sentence_boundary(current_text.strip(), MAX_CHUNK_CHARS)
            for sc in sub_chunks:
                if len(sc) >= MIN_CHUNK_CHARS:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "text": sc.strip(),
                        "char_offset": char_offset,
                        "section_title": current_section,
                        "token_estimate": len(sc.split()),
                    })
                    chunk_index += 1

        doc.close()
        return chunks

    def _parse_docx(self, file_path: str) -> list:
        """
        Parses DOCX using python-docx.
        Respects heading hierarchy, serializes tables as pipe-delimited rows.
        """
        try:
            from docx import Document as DocxDocument
        except ImportError:
            logger.error("python-docx not installed. Cannot parse DOCX.")
            return []

        doc = DocxDocument(file_path)
        chunks = []
        current_section = ""
        current_text = ""
        char_offset = 0
        chunk_index = 0

        def flush(section: str, text: str):
            nonlocal char_offset, chunk_index
            text = text.strip()
            if len(text) < MIN_CHUNK_CHARS:
                return
            sub_chunks = self._split_at_sentence_boundary(text, MAX_CHUNK_CHARS)
            for sc in sub_chunks:
                sc = sc.strip()
                if len(sc) >= MIN_CHUNK_CHARS:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "text": sc,
                        "char_offset": char_offset,
                        "section_title": section,
                        "token_estimate": len(sc.split()),
                    })
                    char_offset += len(sc)
                    chunk_index += 1

        for element in doc.element.body:
            tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag

            if tag == "p":
                try:
                    from docx.oxml.ns import qn
                    style_elem = element.find(qn("w:pPr"))
                    style_name = ""
                    if style_elem is not None:
                        style_ref = style_elem.find(qn("w:pStyle"))
                        if style_ref is not None:
                            style_name = style_ref.get(qn("w:val"), "")

                    text_content = "".join(
                        node.text for node in element.iter()
                        if node.tag.endswith("}t") and node.text
                    )

                    is_heading = any(s.lower() in style_name.lower() for s in ["heading", "title"])

                    if is_heading:
                        flush(current_section, current_text)
                        current_section = text_content.strip()
                        current_text = ""
                    else:
                        current_text += " " + text_content
                except Exception:
                    # Fallback: treat as body text
                    text_content = "".join(
                        node.text for node in element.iter()
                        if hasattr(node, 'text') and node.text
                    )
                    current_text += " " + text_content

            elif tag == "tbl":
                flush(current_section, current_text)
                current_text = ""
                # Serialize table rows
                rows = element.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr")
                table_text = ""
                for row in rows:
                    cells = row.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc")
                    cell_texts = []
                    for cell in cells:
                        cell_text = "".join(
                            node.text for node in cell.iter()
                            if node.tag.endswith("}t") and node.text
                        )
                        cell_texts.append(cell_text.strip())
                    table_text += "| " + " | ".join(cell_texts) + " |\n"

                if len(table_text) >= MIN_CHUNK_CHARS:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "text": table_text.strip(),
                        "char_offset": char_offset,
                        "section_title": current_section,
                        "token_estimate": len(table_text.split()),
                    })
                    char_offset += len(table_text)
                    chunk_index += 1

        flush(current_section, current_text)
        return chunks

    def _parse_text(self, raw_text: str) -> list:
        """
        Stdlib-only plain text parser.
        Splits on double newlines, detects markdown/numbered headers.
        """
        chunks = []
        chunk_index = 0
        char_offset = 0
        current_section = ""
        current_text = ""

        HEADING_RE = re.compile(r"^(#{1,4}\s+.+|[A-Z][^\n]{0,80}\n[-=]{3,}|\d+\.\s+[A-Z].{5,80})$")

        paragraphs = re.split(r"\n\n+", raw_text)

        def flush(section: str, text: str):
            nonlocal char_offset, chunk_index
            text = text.strip()
            if len(text) < MIN_CHUNK_CHARS:
                return
            sub_chunks = self._split_at_sentence_boundary(text, MAX_CHUNK_CHARS)
            for sc in sub_chunks:
                sc = sc.strip()
                if len(sc) >= MIN_CHUNK_CHARS:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "text": sc,
                        "char_offset": char_offset,
                        "section_title": section,
                        "token_estimate": len(sc.split()),
                    })
                    char_offset += len(sc)
                    chunk_index += 1

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if HEADING_RE.match(para):
                flush(current_section, current_text)
                current_section = para.lstrip("#").strip()
                current_text = ""
            else:
                current_text += " " + para

        flush(current_section, current_text)
        return chunks

    def _parse_url(self, url: str) -> list:
        """
        Fetches URL content, extracts main body text using stdlib html.parser.
        Strips nav, footer, scripts. Falls back to all <p> tags if no semantic containers.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        try:
            response = requests.get(url, timeout=8, headers=headers)
            response.raise_for_status()
        except Exception as e:
            logger.warning(f"URL fetch failed for {url}: {e}")
            return []

        extractor = _HTMLContentExtractor()
        extractor.feed(response.text)
        text = extractor.get_text()

        if not text.strip():
            logger.warning(f"No extractable content from {url}")
            return []

        # Prepend source URL as chunk 0
        source_chunk = f"Source: {url}"
        raw_text = source_chunk + "\n\n" + text
        return self._parse_text(raw_text)

    def _split_at_sentence_boundary(self, text: str, max_chars: int) -> list:
        """
        Splits text at sentence boundaries when max_chars is exceeded.
        Never splits mid-sentence. Falls back to hard cut only if no boundary found.
        """
        if len(text) <= max_chars:
            return [text]

        chunks = []
        remaining = text

        while len(remaining) > max_chars:
            # Find last sentence boundary within max_chars
            window = remaining[:max_chars]
            boundary = -1
            for delimiter in [". ", "? ", "! ", ".\n", "?\n", "!\n"]:
                pos = window.rfind(delimiter)
                if pos > boundary:
                    boundary = pos + len(delimiter)

            if boundary > 0:
                chunks.append(remaining[:boundary].strip())
                remaining = remaining[boundary:].strip()
            else:
                # Hard cut: no sentence boundary found
                chunks.append(remaining[:max_chars])
                remaining = remaining[max_chars:]

        if remaining.strip():
            chunks.append(remaining.strip())

        return [c for c in chunks if c]


def post_parse_pipeline(document: Document) -> None:
    """
    Runs after successful parse completion.
    1. Builds TF-IDF vectors for all chunks
    2. Triggers AI document summary via Groq
    3. Extracts domain_tags
    4. Updates document parse_status = "ready"

    All steps wrapped in try/except — parse completion never blocked by AI failures.
    """
    from ai.rag_engine import build_tfidf_index
    from ai.groq_client import GroqClient
    from ai.models import DocumentChunk

    try:
        chunks = DocumentChunk.objects.filter(document=document)
        if chunks.exists():
            build_tfidf_index(chunks)
    except Exception as e:
        logger.error(f"TF-IDF build failed for document {document.id}: {e}")

    groq = GroqClient()

    # Generate AI summary
    try:
        if document.raw_text:
            excerpt = document.raw_text[:1500]
            messages = [
                {
                    "role": "system",
                    "content": "You are a screenplay development assistant for ScriptLab. Analyze documents concisely."
                },
                {
                    "role": "user",
                    "content": f"Summarize this document in 2-3 sentences, focusing on what a screenwriter would find most useful:\n\n{excerpt}"
                }
            ]
            result = groq.call_markdown(messages, temperature=0.3)
            if result["success"]:
                document.ai_summary = result["content"]
    except Exception as e:
        logger.error(f"AI summary failed for document {document.id}: {e}")

    # Extract domain tags
    try:
        if document.raw_text:
            excerpt = document.raw_text[:800]
            messages = [
                {
                    "role": "system",
                    "content": "You are a content classifier for a screenplay writing platform. Return ONLY valid JSON."
                },
                {
                    "role": "user",
                    "content": f'Classify this text. Return JSON: {{"tags": ["tag1", "tag2", "tag3"]}}\n\nText: {excerpt}'
                }
            ]
            result = groq.call_json(messages)
            if result["success"] and "tags" in result["parsed"]:
                document.domain_tags = result["parsed"]["tags"][:10]
    except Exception as e:
        logger.error(f"Tag extraction failed for document {document.id}: {e}")

    # Finalize document
    try:
        chunk_count = DocumentChunk.objects.filter(document=document).count()
        document.parse_status = "ready"
        document.chunk_count = chunk_count
        document.save(update_fields=["ai_summary", "domain_tags", "parse_status", "chunk_count"])
    except Exception as e:
        logger.error(f"Document finalization failed for document {document.id}: {e}")
