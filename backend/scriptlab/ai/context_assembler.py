"""
ScriptLab — AI Context Configuration
======================================
Assembles multi-source context for every Groq call.
Enforces strict token budgets per the MODULE_CONFIG from Phase 0.

Enabled modules:
  document_intelligence: YES — RAG over reference scripts and character bibles
  web_search:            NO  — Screenwriting is closed-domain; web adds noise
  url_fetching:          NO  — No URL import use case in screenplay authoring
  db_context:            YES — models: Screenplay, Character, Scene — core creative context
  actionable_responses:  YES — Voice checks, dialogue suggestions, scene flags

Token budget:
  system_prompt:      300
  db_context:         500 tokens
  rag_chunks:         700 tokens
  web_results:          0 tokens (disabled)
  url_content:          0 tokens (disabled)
  history:            700 tokens
  user_message:       200 tokens
  total:            <=2500
"""

import re
import logging
from datetime import date
from typing import Optional

from ai.groq_client import GroqClient

logger = logging.getLogger(__name__)

RECENCY_SIGNALS = [
    "latest", "current", "today", "recent", "update", "new",
    "how to", "what is", "documentation",
]

GROQ = GroqClient()


class ContextAssembler:
    """
    Builds the assembled messages list for every Groq call in ScriptLab.
    Aggregates system prompt, DB context, RAG chunks, conversation history,
    and enforces token budget with graceful degradation.
    """

    TOKEN_BUDGET = {
        "system_prompt": 300,
        "db_context": 500,
        "rag_chunks": 700,
        "history": 700,
        "user_message": 200,
        "total": 2500,
    }

    def build(self, user, session, user_message: str, options: dict = None) -> list:
        """
        Main entry point. Returns assembled messages list ready for Groq.
        options keys: rag_context (str), active_screenplay_id (int)
        """
        options = options or {}

        system = self._build_system_prompt(user, session)
        db_ctx = self._get_db_context(user, session)
        rag_ctx = options.get("rag_context", "")
        history = self._get_conversation_history(session)

        return self._assemble_final_messages(
            system=system,
            db_ctx=db_ctx,
            rag_ctx=rag_ctx,
            web_ctx="",  # disabled
            url_ctx="",  # disabled
            history=history,
            user_msg=user_message,
        )

    def _build_system_prompt(self, user, session) -> str:
        """
        Domain-specific system prompt for ScriptLab.
        Includes user identity, role, session type, active data sources, and tone guidelines.
        """
        role_descriptions = {
            "screenwriter": "primary screenwriter working on their own screenplay",
            "co_author": "co-author collaborating on a shared screenplay project",
            "editor": "story editor reviewing and providing structural feedback",
            "producer": "producer reviewing screenplay progress and development status",
        }
        role_desc = role_descriptions.get(user.role, "screenplay collaborator")
        full_name = user.get_full_name() or user.email

        session_purpose = {
            "general": "general screenplay assistance and creative discussion",
            "document_qa": "answering questions about an uploaded reference document",
            "screenplay_assistant": "active screenplay development co-author session",
            "character_coach": "character voice coaching and consistency analysis",
        }.get(session.session_type, "screenplay assistance")

        active_sources = ["workspace data (your screenplay, characters, scenes)"]
        if session.pinned_document:
            active_sources.append(f"reference document: \"{session.pinned_document.title}\"")

        sources_summary = ", ".join(active_sources)

        return (
            f"You are an expert screenplay development AI co-author for ScriptLab — "
            f"a professional collaborative screenwriting platform.\n\n"
            f"User: {full_name} | Role: {role_desc}\n"
            f"Session purpose: {session_purpose}\n"
            f"Active data sources: {sources_summary}\n"
            f"Today's date: {date.today().isoformat()}\n\n"
            f"Your expertise: dialogue craft, character voice consistency, narrative structure, "
            f"three-act pacing, scene construction, and the Syd Field / Blake Snyder story frameworks.\n\n"
            f"Tone: Collaborative and precise. Speak like an experienced script editor — "
            f"direct feedback, specific suggestions, no vague encouragement.\n\n"
            f"Output format: Clean Markdown. Use **bold** for key terms, ## for section headers when producing reports. "
            f"For JSON requests, return ONLY valid JSON with no prose."
        )

    def _get_db_context(self, user, session) -> str:
        """
        Builds compact, AI-readable snapshot of user's screenplay workspace.
        Fetches Screenplay, Character, and Scene data for context.
        Compresses to summary lines if over token budget.
        """
        try:
            from screenplay.models import Screenplay, Character, Scene
            lines = []

            # Active screenplays
            screenplays = Screenplay.objects.filter(owner=user).order_by("-updated_at")[:3]
            if screenplays.exists():
                sp_list = []
                for sp in screenplays:
                    sp_list.append(
                        f"  - \"{sp.title}\" | genre: {sp.genre} | status: {sp.status} "
                        f"| pages: {sp.current_page_count}/{sp.target_pages}"
                    )
                lines.append(f"[Screenplays] ({screenplays.count()} total):\n" + "\n".join(sp_list))

            # Active screenplay context from session
            active_screenplay = None
            if hasattr(session, "screenplay") and session.screenplay:
                active_screenplay = session.screenplay

            if active_screenplay:
                # Characters in active screenplay
                characters = Character.objects.filter(screenplay=active_screenplay).order_by("name")[:8]
                if characters.exists():
                    char_list = []
                    for c in characters:
                        voice_hint = (c.voice_description[:60] + "...") if c.voice_description else "no voice profile"
                        char_list.append(
                            f"  - {c.name} ({c.role_type}) | {voice_hint}"
                        )
                    lines.append(f"[Characters in \"{active_screenplay.title}\"]:\n" + "\n".join(char_list))

                # Recent scenes
                recent_scenes = Scene.objects.filter(
                    screenplay=active_screenplay, status__in=["draft", "in_review", "approved"]
                ).order_by("act", "scene_number")[:5]
                if recent_scenes.exists():
                    scene_list = []
                    for s in recent_scenes:
                        scene_list.append(
                            f"  - Scene {s.scene_number} (Act {s.act}) | {s.heading} | status: {s.status}"
                        )
                    lines.append(f"[Recent Scenes in \"{active_screenplay.title}\"]:\n" + "\n".join(scene_list))

            if not lines:
                return ""

            db_text = "\n\n".join(lines)

            # Token budget check
            if GROQ.count_tokens(db_text) > self.TOKEN_BUDGET["db_context"]:
                # Compress to summary lines
                summary_lines = []
                if screenplays.exists():
                    summary_lines.append(
                        f"[Screenplays]: {screenplays.count()} projects, "
                        f"most recent: \"{screenplays.first().title}\" ({screenplays.first().status})"
                    )
                if active_screenplay:
                    char_count = Character.objects.filter(screenplay=active_screenplay).count()
                    scene_count = Scene.objects.filter(screenplay=active_screenplay).count()
                    summary_lines.append(
                        f"[Active Screenplay]: \"{active_screenplay.title}\" — "
                        f"{char_count} characters, {scene_count} scenes"
                    )
                db_text = "\n".join(summary_lines)

            return db_text

        except Exception as e:
            logger.warning(f"DB context build failed: {e}")
            return ""

    def _get_web_context(self, query: str) -> str:
        """Web search disabled for ScriptLab (see module config above)."""
        return ""

    def _get_url_content(self, message: str) -> str:
        """URL fetching disabled for ScriptLab (see module config above)."""
        return ""

    def _get_conversation_history(self, session, last_n: int = 8) -> list:
        """
        Fetches last N messages from the session.
        Applies token truncation from middle if over budget.
        Keeps first 2 + last 6 when truncating (preserves intent and recency).
        """
        from ai.models import ChatMessage

        try:
            messages = list(
                ChatMessage.objects.filter(session=session)
                .exclude(role="system")
                .order_by("-created_at")[:last_n]
            )
            messages.reverse()

            history = [{"role": m.role, "content": m.content} for m in messages]

            # Token budget check
            total_tokens = sum(GROQ.count_tokens(m["content"]) for m in history)
            if total_tokens > self.TOKEN_BUDGET["history"]:
                # Keep first 2 + last 6
                if len(history) > 8:
                    history = history[:2] + history[-6:]

            return history
        except Exception as e:
            logger.warning(f"History fetch failed: {e}")
            return []

    def _assemble_final_messages(
        self,
        system: str,
        db_ctx: str,
        rag_ctx: str,
        web_ctx: str,
        url_ctx: str,
        history: list,
        user_msg: str,
    ) -> list:
        """
        Assembles final messages list in priority order.
        Applies budget enforcement cascade if over 2500 tokens.

        Priority:
        1. System message (never cut)
        2. Aggregated context message (db + rag + web + url)
        3. Conversation history
        4. User message (never cut)
        """
        # Build context block
        context_parts = []
        if db_ctx:
            context_parts.append(f"--- Your Screenplay Workspace ---\n{db_ctx}")
        if rag_ctx:
            context_parts.append(f"--- Reference Document Context ---\n{rag_ctx}")
        if web_ctx:
            context_parts.append(f"--- Live Web Context ---\n{web_ctx}")
        if url_ctx:
            context_parts.append(f"--- Page Content ---\n{url_ctx}")

        context_message = "\n\n".join(context_parts)

        messages = [{"role": "system", "content": system}]
        if context_message:
            messages.append({"role": "user", "content": context_message})
            messages.append({
                "role": "assistant",
                "content": "Understood. I have your screenplay context. How can I help?",
            })

        messages.extend(history)
        messages.append({"role": "user", "content": user_msg})

        # Token budget enforcement cascade
        def total_tokens():
            return sum(GROQ.count_tokens(m["content"]) for m in messages)

        if total_tokens() > self.TOKEN_BUDGET["total"]:
            # Cut 1: Trim RAG to top 2 chunks (rough approximation: cut last 30%)
            if rag_ctx and len(messages) > 2:
                trimmed_rag = GROQ.truncate_to_budget(rag_ctx, 450)
                context_parts_new = []
                if db_ctx:
                    context_parts_new.append(f"--- Your Screenplay Workspace ---\n{db_ctx}")
                context_parts_new.append(f"--- Reference Document Context ---\n{trimmed_rag}")
                new_context = "\n\n".join(context_parts_new)
                if len(messages) > 1:
                    messages[1]["content"] = new_context

        if total_tokens() > self.TOKEN_BUDGET["total"]:
            # Cut 2: Compress DB context to one-liner
            if db_ctx and len(messages) > 1:
                compressed = db_ctx.split("\n")[0]  # just the first line
                context_parts_new = [f"--- Your Screenplay Workspace ---\n{compressed}"]
                if rag_ctx:
                    context_parts_new.append(f"--- Reference Document Context ---\n{rag_ctx[:400]}")
                messages[1]["content"] = "\n\n".join(context_parts_new)

        if total_tokens() > self.TOKEN_BUDGET["total"]:
            # Cut 3: Trim history to last 4 messages
            history_start = None
            for i, m in enumerate(messages):
                if m.get("role") == "user" and i > 2:
                    history_start = i
                    break
            if history_start and history_start < len(messages) - 1:
                user_msg_final = messages[-1]
                history_slice = messages[history_start:-1][-4:]
                messages = messages[:history_start] + history_slice + [user_msg_final]

        return messages
