"""
ScriptLab AI Signals
=====================
Ambient AI triggers wired to post_save signals.
All handlers are non-blocking — saves always complete regardless of AI outcome.
"""

import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)


@receiver(post_save, sender="screenplay.Scene")
def ambient_scene_summary(sender, instance, created, **kwargs):
    """
    Fires on every Scene save.
    Generates AI summary if content has changed significantly.
    Never blocks the save operation.
    """
    try:
        if not instance.content or len(instance.content) < 50:
            return

        # Avoid re-running if summary already exists and content likely hasn't changed much
        # Simple heuristic: re-run if ai_summary is empty
        if instance.ai_summary:
            return

        from ai.domain_assistant import DomainAssistant
        assistant = DomainAssistant()
        assistant.generate_auto_summary(instance)
    except Exception as e:
        logger.warning(f"Ambient scene summary failed for scene {instance.pk}: {e}")


@receiver(post_save, sender="screenplay.Character")
def ambient_character_voice_profile(sender, instance, created, **kwargs):
    """
    Fires when a Character is saved with voice_description or backstory content.
    Builds AI voice fingerprint if profile is missing or character was just created.
    Never blocks the save.
    """
    try:
        if not (instance.voice_description or instance.backstory or instance.motivation):
            return

        # Only build profile if ai_metadata is empty (first time or reset)
        if instance.ai_metadata:
            return

        from ai.smart_features import build_character_voice_profile
        build_character_voice_profile(instance)
    except Exception as e:
        logger.warning(f"Ambient character profile failed for {instance.pk}: {e}")


@receiver(post_save, sender="screenplay.Screenplay")
def ambient_screenplay_summary(sender, instance, created, **kwargs):
    """
    Fires when a Screenplay is saved.
    Generates high-level story summary if logline or title changed and summary is empty.
    """
    try:
        if not instance.logline and not instance.title:
            return

        if instance.ai_summary:
            return

        from ai.domain_assistant import DomainAssistant
        assistant = DomainAssistant()
        assistant.generate_auto_summary(instance)
    except Exception as e:
        logger.warning(f"Ambient screenplay summary failed for {instance.pk}: {e}")


@receiver(post_save, sender="ai.Document")
def trigger_parse_on_upload(sender, instance, created, **kwargs):
    """
    Fires when a new Document is saved with parse_status="pending".
    Runs full parse -> post_parse_pipeline -> run_document_analysis chain.
    Sets parse_status="failed" on any unhandled exception.
    """
    if not created:
        return
    if instance.parse_status != "pending":
        return

    try:
        from ai.models import Document, DocumentChunk
        from ai.parser import DocumentParser, post_parse_pipeline
        from ai.domain_assistant import DomainAssistant

        # Update status to processing
        Document.objects.filter(pk=instance.pk).update(parse_status="processing")
        instance.parse_status = "processing"

        # Parse document
        parser = DocumentParser()
        chunks = parser.parse(instance)

        if chunks:
            # Bulk create chunks
            chunk_objects = [
                DocumentChunk(
                    document=instance,
                    chunk_index=c["chunk_index"],
                    text=c["text"],
                    char_offset=c["char_offset"],
                    section_title=c.get("section_title", ""),
                    token_estimate=c.get("token_estimate", len(c["text"].split())),
                    tfidf_vector={},
                    keyword_index=[],
                )
                for c in chunks
            ]
            DocumentChunk.objects.bulk_create(chunk_objects)
            logger.info(f"Created {len(chunk_objects)} chunks for document {instance.pk}")

        # Re-fetch fresh instance for post-parse pipeline
        fresh = Document.objects.get(pk=instance.pk)
        post_parse_pipeline(fresh)

        # Full document analysis
        assistant = DomainAssistant()
        assistant.run_document_analysis(fresh)

    except Exception as e:
        logger.error(f"Document parse failed for document {instance.pk}: {e}")
        try:
            from ai.models import Document
            Document.objects.filter(pk=instance.pk).update(
                parse_status="failed",
                parse_error=str(e)[:500],
            )
        except Exception as inner_e:
            logger.error(f"Failed to update document error status: {inner_e}")


@receiver(post_save, sender="ai.ChatMessage")
def update_session_token_count(sender, instance, created, **kwargs):
    """
    Tracks cumulative token usage and message count per session.
    Updates session.context_metadata on every new message.
    """
    if not created:
        return

    try:
        from ai.models import ChatSession
        from datetime import datetime
        session = instance.session
        meta = session.context_metadata or {}
        meta["total_tokens"] = meta.get("total_tokens", 0) + (instance.token_count or 0)
        meta["message_count"] = meta.get("message_count", 0) + 1
        meta["last_active"] = datetime.utcnow().isoformat()
        ChatSession.objects.filter(pk=session.pk).update(context_metadata=meta)
    except Exception as e:
        logger.warning(f"Session token count update failed: {e}")
