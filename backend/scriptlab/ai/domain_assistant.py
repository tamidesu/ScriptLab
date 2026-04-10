"""
ScriptLab Domain Assistant
===========================
Orchestrates AI interactions for screenplay writing.
Intent classification, chat handling, actionable responses,
character voice analysis, scene analysis, and ambient AI summaries.
"""

import logging
import json
from datetime import date
from typing import Optional

from ai.groq_client import GroqClient
from ai.context_assembler import ContextAssembler
from ai.rag_engine import run_rag_query

logger = logging.getLogger(__name__)

GROQ = GroqClient()
ASSEMBLER = ContextAssembler()

# Intent classification keyword map
INTENT_MAP = {
    "summarize": {
        "keywords": ["summarize", "summary", "overview", "tldr", "brief", "recap", "outline"],
        "response_format": "markdown",
        "temperature": 0.2,
        "use_cot": False,
        "action_type": None,
    },
    "retrieve": {
        "keywords": ["find", "show", "list", "what are", "give me", "where", "which scenes", "how many"],
        "response_format": "markdown",
        "temperature": 0.3,
        "use_cot": False,
        "action_type": None,
    },
    "analyze": {
        "keywords": ["analyze", "evaluate", "compare", "assess", "why", "pacing", "structure", "arc", "theme"],
        "response_format": "markdown",
        "temperature": 0.5,
        "use_cot": True,
        "action_type": None,
    },
    "create": {
        "keywords": ["create", "generate", "draft", "write", "make", "build", "add a scene", "new character"],
        "response_format": "action_payload",
        "temperature": 0.7,
        "use_cot": False,
        "action_type": "create_entity",
    },
    "recommend": {
        "keywords": ["suggest", "recommend", "what should", "next step", "improve", "better", "fix", "rewrite"],
        "response_format": "markdown",
        "temperature": 0.6,
        "use_cot": True,
        "action_type": "patch_entity",
    },
    "voice_check": {
        "keywords": [
            "character voice", "sound like", "consistent", "out of character", "would say",
            "dialogue check", "check voice", "is this in character",
        ],
        "response_format": "json",
        "temperature": 0.3,
        "use_cot": False,
        "action_type": "replace_dialogue",
    },
    "ask_document": {
        "keywords": [
            "in the document", "according to", "does it say", "reference script",
            "source material", "section", "page", "in the script", "from the document",
        ],
        "response_format": "markdown",
        "temperature": 0.3,
        "use_cot": False,
        "action_type": "scroll_to_chunk",
    },
    "default": {
        "keywords": [],
        "response_format": "markdown",
        "temperature": 0.6,
        "use_cot": False,
        "action_type": None,
    },
}


def classify_intent(message: str) -> dict:
    """
    Keyword-based intent classifier. Fast and predictable.
    Checks against INTENT_MAP keywords in priority order.
    Returns full intent config dict.
    """
    message_lower = message.lower()

    for intent_name, config in INTENT_MAP.items():
        if intent_name == "default":
            continue
        for keyword in config["keywords"]:
            if keyword in message_lower:
                return {"intent": intent_name, **config}

    return {"intent": "default", **INTENT_MAP["default"]}


def build_action_buttons(intent: str, ai_output: dict, user, context: dict = None) -> list:
    """
    Generates domain-specific action_buttons for actionable AI intents.
    Buttons map directly to ScriptLab frontend handlers and API endpoints.
    """
    context = context or {}
    buttons = []

    screenplay_id = context.get("screenplay_id")
    scene_id = context.get("scene_id")
    character_id = context.get("character_id")
    doc_id = context.get("document_id")
    chunk_id = context.get("chunk_id")

    if intent == "create":
        entity_type = ai_output.get("entity_type", "scene")
        suggested_fields = ai_output.get("suggested_fields", {})
        endpoint = (
            f"/api/screenplay/screenplays/{screenplay_id}/scenes/"
            if screenplay_id
            else "/api/screenplay/scenes/"
        )
        buttons = [
            {
                "label": "Save as Draft",
                "action_type": "create_entity",
                "endpoint": endpoint,
                "method": "POST",
                "payload": {**suggested_fields, "status": "draft"},
                "confirm_required": False,
            },
            {
                "label": "Edit & Save",
                "action_type": "open_form_prefilled",
                "endpoint": endpoint,
                "method": "POST",
                "payload": suggested_fields,
                "confirm_required": False,
            },
        ]

    elif intent == "voice_check":
        flagged_lines = ai_output.get("flagged_lines", [])
        alternatives = ai_output.get("alternative_suggestions", {})
        buttons = []
        for i, line in enumerate(flagged_lines[:3]):
            opts = alternatives.get(str(i), alternatives.get(i, []))
            for j, alt in enumerate(opts[:2]):
                label = f"Use: \"{alt[:40]}...\"" if len(alt) > 40 else f"Use: \"{alt}\""
                buttons.append({
                    "label": label,
                    "action_type": "replace_dialogue",
                    "endpoint": (
                        f"/api/screenplay/scenes/{scene_id}/"
                        if scene_id
                        else "/api/screenplay/scenes/"
                    ),
                    "method": "PATCH",
                    "payload": {
                        "replace_line": line.get("original", ""),
                        "with_line": alt,
                    },
                    "confirm_required": False,
                })
        if character_id:
            buttons.append({
                "label": "View Character Arc",
                "action_type": "navigate",
                "endpoint": f"/api/screenplay/characters/{character_id}/arc/",
                "method": "GET",
                "payload": {},
                "confirm_required": False,
            })
        if scene_id:
            buttons.append({
                "label": "Flag for Co-Author",
                "action_type": "create_entity",
                "endpoint": f"/api/screenplay/scenes/{scene_id}/notes/",
                "method": "POST",
                "payload": {
                    "note_type": "character",
                    "content": ai_output.get("summary", "Character voice inconsistency flagged by AI"),
                },
                "confirm_required": False,
            })

    elif intent == "recommend":
        if scene_id:
            buttons = [
                {
                    "label": "Apply Recommendation",
                    "action_type": "patch_entity",
                    "endpoint": f"/api/screenplay/scenes/{scene_id}/",
                    "method": "PATCH",
                    "payload": context.get("patch_payload", {}),
                    "confirm_required": True,
                },
            ]

    elif intent == "analyze":
        buttons = []
        if screenplay_id:
            buttons.append({
                "label": "Save Analysis Report",
                "action_type": "create_entity",
                "endpoint": "/api/ai/sessions/",
                "method": "POST",
                "payload": {
                    "title": "Story Analysis",
                    "content": ai_output.get("content", ""),
                },
                "confirm_required": False,
            })

    elif intent == "ask_document":
        if doc_id and chunk_id:
            buttons = [
                {
                    "label": "View in Document",
                    "action_type": "scroll_to_chunk",
                    "endpoint": f"/api/ai/documents/{doc_id}/chunks/{chunk_id}/",
                    "method": "GET",
                    "payload": {},
                    "confirm_required": False,
                }
            ]

    return buttons


class DomainAssistant:
    """
    Main AI orchestrator for ScriptLab.
    Handles all chat interactions, voice checks, scene analysis,
    and ambient AI summary generation.
    """

    def chat(self, user, session, user_message: str, options: dict = None) -> dict:
        """
        Full pipeline for every chat interaction.

        1. Classify intent
        2. Determine context sources
        3. Run RAG if document_qa session or ask_document intent
        4. Assemble context
        5. Call Groq
        6. Parse response, build action_buttons
        7. Save messages to DB
        8. Return structured response
        """
        from ai.models import ChatMessage

        options = options or {}
        intent_config = classify_intent(user_message)
        intent = intent_config["intent"]

        # RAG if applicable
        rag_context = ""
        sources = []
        rag_answer = ""
        if (intent == "ask_document" or session.session_type == "document_qa") and session.pinned_document:
            try:
                rag_result = run_rag_query(user_message, session.pinned_document, session)
                rag_context = rag_result.get("answer_with_inline_refs", "")
                sources = rag_result.get("citations", [])
                rag_answer = rag_result.get("answer", "")
            except Exception as e:
                logger.error(f"RAG failed: {e}")

        # Build context
        assembled = ASSEMBLER.build(
            user=user,
            session=session,
            user_message=user_message,
            options={"rag_context": rag_context},
        )

        # Groq call
        if intent_config["response_format"] == "json" or intent == "voice_check":
            result = GROQ.call_json(assembled, temperature=intent_config["temperature"])
            content = json.dumps(result["parsed"]) if result["success"] else result.get("raw", "")
            tokens_used = GROQ.count_tokens(content)
        elif intent_config.get("use_cot"):
            result = GROQ.call(
                assembled,
                response_format=intent_config["response_format"],
                temperature=intent_config["temperature"],
                use_cot=True,
            )
            content = result["content"]
            tokens_used = result.get("tokens_used", 0)
        else:
            result = GROQ.call_markdown(assembled, temperature=intent_config["temperature"])
            content = result["content"]
            tokens_used = result.get("tokens_used", 0)

        # For RAG sessions, use the grounded answer
        if rag_context and session.session_type == "document_qa":
            content = rag_context

        # Parse action payload if create intent
        action_payload = {}
        if intent == "create" and content:
            try:
                json_start = content.rfind("{")
                json_end = content.rfind("}") + 1
                if json_start >= 0:
                    action_payload = json.loads(content[json_start:json_end])
            except Exception:
                pass

        # Build action buttons
        context_meta = {
            "screenplay_id": options.get("screenplay_id"),
            "scene_id": options.get("scene_id"),
            "character_id": options.get("character_id"),
            "document_id": session.pinned_document.id if session.pinned_document else None,
            "chunk_id": sources[0].get("chunk_id") if sources else None,
        }

        parsed_output = action_payload if action_payload else {"content": content}
        action_buttons = build_action_buttons(intent, parsed_output, user, context_meta)

        # Save user message
        try:
            user_msg_obj = ChatMessage.objects.create(
                session=session,
                role="user",
                content=user_message,
                token_count=GROQ.count_tokens(user_message),
            )
        except Exception as e:
            logger.error(f"Failed to save user message: {e}")
            user_msg_obj = None

        # Save assistant message
        assistant_msg_obj = None
        try:
            assistant_msg_obj = ChatMessage.objects.create(
                session=session,
                role="assistant",
                content=content,
                token_count=tokens_used,
                sources_used=sources,
                action_buttons=action_buttons,
                metadata={"intent": intent, "format": intent_config["response_format"]},
            )
        except Exception as e:
            logger.error(f"Failed to save assistant message: {e}")

        # Update session metadata
        try:
            meta = session.context_metadata or {}
            meta["total_tokens"] = meta.get("total_tokens", 0) + tokens_used
            meta["message_count"] = meta.get("message_count", 0) + 2
            meta["last_active"] = date.today().isoformat()
            session.context_metadata = meta
            session.save(update_fields=["context_metadata", "updated_at"])
        except Exception as e:
            logger.warning(f"Session metadata update failed: {e}")

        return {
            "message_id": assistant_msg_obj.id if assistant_msg_obj else None,
            "content": content,
            "format": intent_config["response_format"],
            "intent": intent,
            "sources": sources,
            "action_buttons": action_buttons,
            "tokens_used": tokens_used,
            "session_id": session.id,
        }

    def check_character_voice(self, user, character, scene_content: str, session=None) -> dict:
        """
        The North Star AI Moment for ScriptLab.

        Analyzes dialogue in a scene against a character's established voice profile.
        Returns consistency_score, flagged_lines, alternatives, and pacing_note.

        Args:
            character: Character model instance
            scene_content: Full text of the scene being analyzed
        """
        from screenplay.models import Scene

        # Gather character's sample lines from previous scenes
        sample_scenes = Scene.objects.filter(
            characters_in_scene=character,
            status__in=["approved", "in_review"],
        ).order_by("-updated_at")[:5]

        sample_dialogue = ""
        for s in sample_scenes:
            # Extract dialogue lines (lines after character name in screenplay format)
            lines = s.content.split("\n")
            in_dialogue = False
            for line in lines:
                if character.name.upper() in line and not line.startswith("INT.") and not line.startswith("EXT."):
                    in_dialogue = True
                    continue
                if in_dialogue and line.strip() and not line.strip().isupper():
                    sample_dialogue += line.strip() + "\n"
                    in_dialogue = False

        voice_profile = character.voice_description or "No voice profile defined"
        ai_summary = character.ai_summary or "No AI voice analysis available yet"

        # Combine all available character voice data into one grounded reference block.
        # This is the ONLY source of truth the LLM should use for judging consistency.
        voice_reference_parts = []
        if voice_profile and voice_profile != "No voice profile defined":
            voice_reference_parts.append(f"Writer's voice description: {voice_profile[:300]}")
        if ai_summary and ai_summary != "No AI voice analysis available yet":
            voice_reference_parts.append(f"AI voice analysis: {ai_summary[:300]}")
        ai_meta = character.ai_metadata or {}
        if ai_meta.get("vocabulary_level"):
            voice_reference_parts.append(f"Vocabulary level: {ai_meta['vocabulary_level']}")
        if ai_meta.get("sentence_style"):
            voice_reference_parts.append(f"Sentence style: {ai_meta['sentence_style']}")
        if ai_meta.get("emotional_register"):
            voice_reference_parts.append(f"Emotional register: {ai_meta['emotional_register']}")
        if ai_meta.get("verbal_tics"):
            voice_reference_parts.append(f"Verbal tics: {', '.join(ai_meta['verbal_tics'][:5])}")
        if ai_meta.get("avoid_words"):
            voice_reference_parts.append(f"Words/phrases to avoid: {', '.join(ai_meta['avoid_words'][:5])}")

        voice_reference = "\n".join(voice_reference_parts) if voice_reference_parts else "No voice profile defined yet."

        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a screenplay character consistency expert for ScriptLab. "
                    f"Today: {date.today().isoformat()}.\n\n"
                    f"YOUR ONLY JOB: decide whether each dialogue line matches the character's "
                    f"own voice profile provided in the user message. Nothing else.\n\n"
                    f"RULES — read carefully:\n"
                    f"1. Return ONLY valid JSON. No prose, no markdown fences.\n"
                    f"2. consistency_score is a decimal between 0.0 and 1.0. "
                    f"   Judge it against THIS character's profile, not against general "
                    f"   screenwriting quality. A line can be simple, short, or plain and "
                    f"   still be perfectly in-voice if that is how this character speaks.\n"
                    f"3. A line is off-voice ONLY if it contradicts the character's own "
                    f"   profile: wrong vocabulary level, wrong emotional register, wrong "
                    f"   sentence style, or uses words the profile says to avoid. "
                    f"   Do NOT flag a line for being too short, too plain, or insufficiently "
                    f"   dramatic — those are not voice violations.\n"
                    f"4. flagged_lines must be [] when no line violates the profile. "
                    f"   Only flag genuine contradictions, not imperfections.\n"
                    f"5. alternative_suggestions must be {{}} when flagged_lines is []. "
                    f"   Only provide alternatives for flagged lines.\n"
                    f"6. Every alternative you suggest must itself be consistent with "
                    f"   this character's profile — apply the same standard to your own "
                    f"   suggestions as you apply to the original lines."
                )
            },
            {
                "role": "user",
                "content": (
                    f"CHARACTER: {character.name} ({character.role_type})\n\n"
                    f"VOICE PROFILE (use this as the sole standard for consistency):\n"
                    f"{voice_reference}\n\n"
                    f"SAMPLE DIALOGUE FROM THIS CHARACTER'S APPROVED SCENES "
                    f"(these lines are confirmed in-voice — use them to calibrate your judgment):\n"
                    f"{sample_dialogue[:600] if sample_dialogue else 'None available yet.'}\n\n"
                    f"SCENE TO ANALYZE:\n{scene_content[:800]}\n\n"
                    f"Analyze only the lines spoken by {character.name}. "
                    f"For each line, ask: does it contradict any specific trait in the "
                    f"voice profile above? If not, it is in-voice — do not flag it.\n\n"
                    f"Return this exact JSON (all fields required, no placeholders):\n"
                    f"{{\n"
                    f"  \"consistency_score\": <decimal 0.0-1.0>,\n"
                    f"  \"summary\": \"<one sentence: how well does the dialogue match this character's profile>\",\n"
                    f"  \"flagged_lines\": [\n"
                    f"    {{\"original\": \"<exact line from the scene>\", "
                    f"\"issue\": \"<which specific profile trait this line contradicts>\"}}\n"
                    f"  ],\n"
                    f"  \"alternative_suggestions\": {{\n"
                    f"    \"0\": [\"<rewrite 1>\", \"<rewrite 2>\", \"<rewrite 3>\"]\n"
                    f"  }},\n"
                    f"  \"pacing_note\": \"<one sentence on scene tempo>\"\n"
                    f"}}"
                )
            }
        ]

        result = GROQ.call_json(messages, temperature=0.1)

        if result["success"]:
            analysis = result["parsed"]
        else:
            analysis = {
                "consistency_score": 0.5,
                "summary": "Could not complete voice analysis. Please try again.",
                "flagged_lines": [],
                "alternative_suggestions": {},
                "pacing_note": "Analysis unavailable.",
            }

        # Build action buttons for voice check
        buttons = build_action_buttons("voice_check", analysis, user, {
            "character_id": character.id,
        })

        return {
            "character": character.name,
            "analysis": analysis,
            "action_buttons": buttons,
        }

    def generate_entity_report(self, user, entity_type: str, entity_id: int) -> dict:
        """
        On-demand professional report for any screenplay entity (screenplay, scene, character).
        """
        context = ""
        title = ""

        try:
            if entity_type == "screenplay":
                from screenplay.models import Screenplay
                entity = Screenplay.objects.get(id=entity_id, owner=user)
                title = entity.title
                context = (
                    f"Title: {entity.title}\nGenre: {entity.genre}\nTone: {entity.tone}\n"
                    f"Status: {entity.status}\nPages: {entity.current_page_count}/{entity.target_pages}\n"
                    f"Logline: {entity.logline}\nAI Summary: {entity.ai_summary}"
                )
            elif entity_type == "character":
                from screenplay.models import Character
                entity = Character.objects.get(id=entity_id, screenplay__owner=user)
                title = entity.name
                context = (
                    f"Name: {entity.name}\nRole: {entity.role_type}\nAge: {entity.age}\n"
                    f"Backstory: {entity.backstory}\nMotivation: {entity.motivation}\n"
                    f"Voice: {entity.voice_description}\nArc: {entity.arc_summary}"
                )
            elif entity_type == "scene":
                from screenplay.models import Scene
                entity = Scene.objects.get(id=entity_id, screenplay__owner=user)
                title = entity.heading
                context = (
                    f"Scene {entity.scene_number}, Act {entity.act}\n"
                    f"Heading: {entity.heading}\nType: {entity.scene_type}\n"
                    f"Synopsis: {entity.synopsis}\nStatus: {entity.status}\n"
                    f"Content:\n{entity.content[:800]}"
                )
        except Exception as e:
            logger.error(f"Entity fetch for report failed: {e}")
            return {"success": False, "error": str(e)}

        messages = [
            {
                "role": "system",
                "content": f"You are a professional screenplay analyst for ScriptLab. Write clear, actionable reports."
            },
            {
                "role": "user",
                "content": (
                    f"Write a professional {entity_type} report for \"{title}\".\n\n"
                    f"Data:\n{context}\n\n"
                    f"Include:\n"
                    f"## Overview\n## Key Strengths\n## Areas for Development\n## Recommendations\n\n"
                    f"Be specific. Use the provided data. Do not invent facts."
                )
            }
        ]

        result = GROQ.call_markdown(messages, temperature=0.5)

        action_buttons = [
            {
                "label": "Save Report",
                "action_type": "create_entity",
                "endpoint": "/api/ai/sessions/",
                "method": "POST",
                "payload": {
                    "title": f"{entity_type.title()} Report: {title}",
                    "content": result["content"],
                },
                "confirm_required": False,
            }
        ]

        return {
            "success": result["success"],
            "entity_type": entity_type,
            "entity_id": entity_id,
            "title": title,
            "report": result["content"],
            "action_buttons": action_buttons,
            "tokens_used": result.get("tokens_used", 0),
        }

    def generate_auto_summary(self, instance) -> None:
        """
        Ambient AI. Generates 2-3 sentence executive summary.
        Stored in instance.ai_summary. Never blocks the save.
        """
        try:
            text_fields = []
            for field_name in ["content", "logline", "backstory", "voice_description"]:
                val = getattr(instance, field_name, None)
                if val:
                    text_fields.append(val[:400])

            if not text_fields:
                return

            combined_text = " ".join(text_fields)
            model_name = instance.__class__.__name__

            messages = [
                {
                    "role": "system",
                    "content": "You are a screenplay development AI. Write concise, useful summaries for writers."
                },
                {
                    "role": "user",
                    "content": (
                        f"Write a 2-3 sentence summary of this {model_name} that would help "
                        f"a writer or collaborator quickly understand it:\n\n{combined_text}"
                    )
                }
            ]

            result = GROQ.call(messages, temperature=0.2)
            if result["success"] and result["content"]:
                instance.__class__.objects.filter(pk=instance.pk).update(
                    ai_summary=result["content"]
                )
        except Exception as e:
            logger.warning(
                f"Auto summary generation failed for {instance.__class__.__name__} {instance.pk}: {e}"
            )

    def run_document_analysis(self, document) -> dict:
        """
        Full AI analysis of an uploaded document (reference scripts, character bibles, etc.).
        Produces executive summary, key entities, topics, domain tags, and action suggestions.
        All stored in document.ai_metadata.
        Uses CoT for deeper analysis.
        """
        try:
            text_excerpt = document.raw_text[:2000] if document.raw_text else ""
            if not text_excerpt:
                return {}

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a screenplay development analyst for ScriptLab. "
                        "Analyze documents that screenwriters upload as reference material. "
                        "Return ONLY valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Think step by step, then produce the JSON.\n\n"
                        f"Analyze this document and extract the following for a screenwriting context:\n\n"
                        f"Document: {document.title}\n\n"
                        f"Text:\n{text_excerpt}\n\n"
                        f"Return JSON:\n"
                        f"{{\n"
                        f"  \"executive_summary\": \"2-3 sentences\",\n"
                        f"  \"key_entities\": [\n"
                        f"    {{\"name\": \"\", \"type\": \"character|location|theme|concept\", \"description\": \"\"}}\n"
                        f"  ],\n"
                        f"  \"main_topics\": [\"topic1\", \"topic2\"],\n"
                        f"  \"domain_tags\": [\"tag1\", \"tag2\", \"tag3\"],\n"
                        f"  \"action_suggestions\": [\n"
                        f"    \"Suggested action for the screenwriter\"\n"
                        f"  ],\n"
                        f"  \"risk_flags\": [\n"
                        f"    {{\"text\": \"potential issue\", \"severity\": \"low|medium|high\"}}\n"
                        f"  ]\n"
                        f"}}"
                    )
                }
            ]

            result = GROQ.call_json(messages, temperature=0.3)

            if result["success"]:
                analysis = result["parsed"]
                document.ai_metadata = analysis
                document.save(update_fields=["ai_metadata"])
                return analysis
            else:
                logger.warning(f"Document analysis JSON parse failed for document {document.id}")
                return {}

        except Exception as e:
            logger.error(f"Document analysis failed for document {document.id}: {e}")
            return {}
