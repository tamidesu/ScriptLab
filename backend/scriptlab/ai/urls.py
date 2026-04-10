"""
ScriptLab AI URL Configuration
================================
URL routing for all AI features and chat endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DocumentViewSet,
    ChatSessionViewSet,
    ChatMessageViewSet,
    CharacterVoiceCheckView,
    StoryLogicView,
    ActPacingView,
    DialogueAlternativesView,
    EntityReportView,
    DocumentChunkDetailView,
)

router = DefaultRouter()
router.register(r"documents", DocumentViewSet, basename="document")
router.register(r"sessions", ChatSessionViewSet, basename="chat-session")
router.register(r"messages", ChatMessageViewSet, basename="chat-message")

urlpatterns = [
    # Router URLs (CRUD + custom actions)
    path("", include(router.urls)),

    # Standalone AI feature endpoints
    path("voice-check/", CharacterVoiceCheckView.as_view(), name="ai-voice-check"),
    path("story-logic/", StoryLogicView.as_view(), name="ai-story-logic"),
    path("pacing/", ActPacingView.as_view(), name="ai-pacing"),
    path("dialogue-alternatives/", DialogueAlternativesView.as_view(), name="ai-dialogue-alternatives"),
    path("reports/", EntityReportView.as_view(), name="ai-entity-report"),

    # Chunk detail for scroll_to_chunk action button
    path(
        "documents/<int:doc_id>/chunks/<int:chunk_id>/",
        DocumentChunkDetailView.as_view(),
        name="ai-document-chunk-detail",
    ),
]
