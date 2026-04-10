"""
ScriptLab AI Views
===================
ViewSets and standalone views for all AI features.
Standardized response format: {"success": bool, "data": ..., "message": str, "meta": {...}, "ai_meta": {...}}
"""

import logging
from django.db.models import Q
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import Document, DocumentChunk, ChatSession, ChatMessage
from .serializers import (
    DocumentSerializer,
    DocumentUploadSerializer,
    DocumentChunkSerializer,
    ChatSessionSerializer,
    ChatSessionCreateSerializer,
    ChatMessageSerializer,
    ChatRequestSerializer,
    CharacterVoiceCheckSerializer,
)

logger = logging.getLogger(__name__)


def success_response(data=None, message="Success", meta=None, ai_meta=None, status_code=200):
    return Response(
        {
            "success": True,
            "data": data,
            "message": message,
            "meta": meta or {},
            "ai_meta": ai_meta or {},
        },
        status=status_code,
    )


def error_response(errors=None, message="An error occurred", status_code=400):
    return Response(
        {
            "success": False,
            "data": None,
            "message": message,
            "errors": errors or {},
        },
        status=status_code,
    )


class StandardPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            "success": True,
            "data": data,
            "message": "Items retrieved successfully.",
            "meta": {
                "count": self.page.paginator.count,
                "page": self.page.number,
                "page_size": self.page.paginator.per_page,
                "num_pages": self.page.paginator.num_pages,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
            },
            "ai_meta": {},
        })


class DocumentViewSet(viewsets.ModelViewSet):
    """
    CRUD ViewSet for Document model.
    Supports file upload, AI analysis, and chunk listing.
    """

    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "ai_summary"]
    ordering_fields = ["uploaded_at", "title", "parse_status"]
    ordering = ["-uploaded_at"]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user).prefetch_related("chunks")

    def get_serializer_class(self):
        if self.action in ["create", "upload"]:
            return DocumentUploadSerializer
        return DocumentSerializer

    def create(self, request, *args, **kwargs):
        serializer = DocumentUploadSerializer(
            data=request.data,
            context={"request": request},
        )
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Document upload failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        doc = serializer.save()
        return success_response(
            data=DocumentSerializer(doc).data,
            message=f'Document "{doc.title}" uploaded and queued for processing.',
            status_code=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = DocumentSerializer(instance)
        return success_response(
            data=serializer.data,
            message="Document retrieved successfully.",
        )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        # Filter by parse_status
        parse_status = request.query_params.get("parse_status")
        if parse_status:
            queryset = queryset.filter(parse_status=parse_status)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = DocumentSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = DocumentSerializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message="Documents retrieved successfully.",
            meta={"count": queryset.count()},
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        title = instance.title
        instance.delete()
        return success_response(data=None, message=f'Document "{title}" deleted.')

    @action(detail=True, methods=["post"], url_path="analyze")
    def analyze(self, request, pk=None):
        """POST: Trigger or re-run AI analysis on a document."""
        document = self.get_object()

        if document.parse_status != "ready":
            return error_response(
                message=f"Document must be parsed before analysis. Current status: {document.parse_status}",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        try:
            from ai.domain_assistant import DomainAssistant
            assistant = DomainAssistant()
            analysis = assistant.run_document_analysis(document)
            return success_response(
                data=analysis,
                message="Document analysis complete.",
                ai_meta={"document_id": document.id, "title": document.title},
            )
        except Exception as e:
            logger.error(f"Document analysis view failed: {e}")
            return error_response(
                message="Document analysis failed. Please try again.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=["get"], url_path="chunks")
    def chunks(self, request, pk=None):
        """GET: List all chunks for a document."""
        document = self.get_object()
        chunks = document.chunks.all().order_by("chunk_index")

        # Optional section filter
        section = request.query_params.get("section")
        if section:
            chunks = chunks.filter(section_title__icontains=section)

        serializer = DocumentChunkSerializer(chunks, many=True)
        return success_response(
            data=serializer.data,
            message="Document chunks retrieved.",
            meta={"count": chunks.count(), "document_id": document.id},
        )


class ChatSessionViewSet(viewsets.ModelViewSet):
    """
    CRUD ViewSet for ChatSession model.
    Supports chat messaging and voice check actions.
    """

    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["created_at", "updated_at"]
    ordering = ["-updated_at"]

    def get_queryset(self):
        qs = ChatSession.objects.filter(user=self.request.user).select_related(
            "pinned_document", "screenplay"
        )
        session_type = self.request.query_params.get("session_type")
        if session_type:
            qs = qs.filter(session_type=session_type)
        return qs

    def get_serializer_class(self):
        if self.action == "create":
            return ChatSessionCreateSerializer
        return ChatSessionSerializer

    def create(self, request, *args, **kwargs):
        serializer = ChatSessionCreateSerializer(
            data=request.data,
            context={"request": request},
        )
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Session creation failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        session = serializer.save()
        return success_response(
            data=ChatSessionSerializer(session).data,
            message=f'Chat session "{session.title}" created.',
            status_code=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        return success_response(
            data=ChatSessionSerializer(instance).data,
            message="Session retrieved.",
        )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = ChatSessionSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = ChatSessionSerializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message="Sessions retrieved.",
            meta={"count": queryset.count()},
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        title = instance.title
        instance.delete()
        return success_response(data=None, message=f'Session "{title}" deleted.')

    @action(detail=True, methods=["get"], url_path="messages")
    def messages(self, request, pk=None):
        """GET: List messages in a session with optional pagination."""
        session = self.get_object()
        msgs = session.messages.all().order_by("created_at")
        role = request.query_params.get("role")
        if role:
            msgs = msgs.filter(role=role)
        page = self.paginate_queryset(msgs)
        if page is not None:
            serializer = ChatMessageSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = ChatMessageSerializer(msgs, many=True)
        return success_response(
            data=serializer.data,
            message="Messages retrieved.",
            meta={"count": msgs.count()},
        )

    @action(detail=True, methods=["post"], url_path="chat")
    def chat(self, request, pk=None):
        """
        POST: Send a message in this session and get an AI response.
        Triggers the full DomainAssistant pipeline.
        """
        session = self.get_object()

        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Invalid chat request.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        user_message = serializer.validated_data["user_message"]
        options = serializer.validated_data.get("options", {})

        try:
            from ai.domain_assistant import DomainAssistant
            assistant = DomainAssistant()
            result = assistant.chat(
                user=request.user,
                session=session,
                user_message=user_message,
                options=options,
            )
            return success_response(
                data=result,
                message="AI response generated.",
                ai_meta={
                    "intent": result.get("intent"),
                    "tokens_used": result.get("tokens_used"),
                    "format": result.get("format"),
                    "source_count": len(result.get("sources", [])),
                },
            )
        except Exception as e:
            logger.error(f"Chat endpoint error: {e}")
            return error_response(
                message="AI response failed. Please try again.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=["post"], url_path="voice-check")
    def voice_check(self, request, pk=None):
        """
        POST: Run character voice analysis for a given scene.
        The North Star AI Moment.
        """
        session = self.get_object()

        serializer = CharacterVoiceCheckSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Voice check request invalid.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        character_id = serializer.validated_data["character_id"]
        scene_content = serializer.validated_data["scene_content"]

        try:
            from screenplay.models import Character
            character = Character.objects.get(
                id=character_id,
                screenplay__owner=request.user,
            )
        except Exception:
            return error_response(
                message="Character not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        try:
            from ai.domain_assistant import DomainAssistant
            assistant = DomainAssistant()
            result = assistant.check_character_voice(
                user=request.user,
                character=character,
                scene_content=scene_content,
                session=session,
            )
            return success_response(
                data=result,
                message=f"Voice check complete for {character.name}.",
                ai_meta={"character_id": character.id, "character_name": character.name},
            )
        except Exception as e:
            logger.error(f"Voice check endpoint error: {e}")
            return error_response(
                message="Voice check failed. Please try again.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ChatMessageViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only ViewSet for ChatMessage.
    Messages are created via ChatSessionViewSet.chat action.
    """

    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination

    def get_queryset(self):
        return ChatMessage.objects.filter(
            session__user=self.request.user
        ).select_related("session")

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        session_id = request.query_params.get("session_id")
        if session_id:
            queryset = queryset.filter(session_id=session_id)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return success_response(data=serializer.data, message="Messages retrieved.")

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        return success_response(
            data=self.get_serializer(instance).data,
            message="Message retrieved.",
        )


class CharacterVoiceCheckView(APIView):
    """
    POST /api/ai/voice-check/
    Standalone character voice analysis endpoint.
    Does not require an existing chat session.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CharacterVoiceCheckSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Voice check request invalid.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        character_id = serializer.validated_data["character_id"]
        scene_content = serializer.validated_data["scene_content"]

        try:
            from screenplay.models import Character
            character = Character.objects.get(
                id=character_id,
                screenplay__owner=request.user,
            )
        except Exception:
            return error_response(message="Character not found.", status_code=404)

        try:
            from ai.domain_assistant import DomainAssistant
            assistant = DomainAssistant()
            result = assistant.check_character_voice(request.user, character, scene_content)
            return success_response(
                data=result,
                message=f"Voice check complete for {character.name}.",
                ai_meta={
                    "character_id": character.id,
                    "consistency_score": result.get("analysis", {}).get("consistency_score"),
                },
            )
        except Exception as e:
            logger.error(f"CharacterVoiceCheckView error: {e}")
            return error_response(
                message="Voice check failed.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class StoryLogicView(APIView):
    """
    POST /api/ai/story-logic/
    Validates story logic and continuity for a screenplay.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        screenplay_id = request.data.get("screenplay_id")
        if not screenplay_id:
            return error_response(message="screenplay_id is required.")

        try:
            from screenplay.models import Screenplay
            screenplay = Screenplay.objects.get(id=screenplay_id, owner=request.user)
        except Exception:
            return error_response(message="Screenplay not found.", status_code=404)

        try:
            from ai.smart_features import analyze_story_logic
            result = analyze_story_logic(screenplay)
            return success_response(
                data=result,
                message="Story logic analysis complete.",
                ai_meta={"screenplay_id": screenplay.id},
            )
        except Exception as e:
            logger.error(f"StoryLogicView error: {e}")
            return error_response(
                message="Story logic analysis failed.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ActPacingView(APIView):
    """
    POST /api/ai/pacing/
    Analyzes pacing for a specific act in a screenplay.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        screenplay_id = request.data.get("screenplay_id")
        act_number = request.data.get("act_number")

        if not screenplay_id or not act_number:
            return error_response(message="screenplay_id and act_number are required.")

        try:
            act_number = int(act_number)
        except (ValueError, TypeError):
            return error_response(message="act_number must be an integer.")

        try:
            from screenplay.models import Screenplay
            screenplay = Screenplay.objects.get(id=screenplay_id, owner=request.user)
        except Exception:
            return error_response(message="Screenplay not found.", status_code=404)

        try:
            from ai.smart_features import analyze_act_pacing
            result = analyze_act_pacing(screenplay, act_number)
            return success_response(
                data=result,
                message=f"Act {act_number} pacing analysis complete.",
                ai_meta={"screenplay_id": screenplay.id, "act": act_number},
            )
        except Exception as e:
            logger.error(f"ActPacingView error: {e}")
            return error_response(
                message="Pacing analysis failed.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class DialogueAlternativesView(APIView):
    """
    POST /api/ai/dialogue-alternatives/
    Generates alternative dialogue lines in a character's voice.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        character_id = request.data.get("character_id")
        original_line = request.data.get("original_line", "").strip()
        scene_context = request.data.get("scene_context", "").strip()

        if not character_id or not original_line:
            return error_response(message="character_id and original_line are required.")

        if len(original_line) < 5:
            return error_response(message="original_line is too short.")

        try:
            from screenplay.models import Character
            character = Character.objects.get(
                id=character_id,
                screenplay__owner=request.user,
            )
        except Exception:
            return error_response(message="Character not found.", status_code=404)

        try:
            from ai.smart_features import generate_dialogue_alternatives
            result = generate_dialogue_alternatives(character, original_line, scene_context)
            return success_response(
                data=result,
                message=f"Dialogue alternatives generated for {character.name}.",
                ai_meta={"character_id": character.id},
            )
        except Exception as e:
            logger.error(f"DialogueAlternativesView error: {e}")
            return error_response(
                message="Dialogue generation failed.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class EntityReportView(APIView):
    """
    POST /api/ai/reports/
    Generates a professional AI report for a screenplay entity.
    Supported entity_type values: screenplay, character, scene
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        entity_type = request.data.get("entity_type", "").lower()
        entity_id = request.data.get("entity_id")

        if entity_type not in ["screenplay", "character", "scene"]:
            return error_response(
                message="entity_type must be one of: screenplay, character, scene."
            )

        if not entity_id:
            return error_response(message="entity_id is required.")

        try:
            entity_id = int(entity_id)
        except (ValueError, TypeError):
            return error_response(message="entity_id must be an integer.")

        try:
            from ai.domain_assistant import DomainAssistant
            assistant = DomainAssistant()
            result = assistant.generate_entity_report(request.user, entity_type, entity_id)
            return success_response(
                data=result,
                message=f"{entity_type.title()} report generated.",
                ai_meta={
                    "entity_type": entity_type,
                    "entity_id": entity_id,
                    "tokens_used": result.get("tokens_used", 0),
                },
            )
        except Exception as e:
            logger.error(f"EntityReportView error: {e}")
            return error_response(
                message="Report generation failed.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class DocumentChunkDetailView(APIView):
    """
    GET /api/ai/documents/{doc_id}/chunks/{chunk_id}/
    Returns a specific chunk for the scroll_to_chunk action button.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, doc_id, chunk_id):
        try:
            document = Document.objects.get(id=doc_id, owner=request.user)
        except Document.DoesNotExist:
            return error_response(message="Document not found.", status_code=404)

        try:
            chunk = DocumentChunk.objects.get(id=chunk_id, document=document)
        except DocumentChunk.DoesNotExist:
            return error_response(message="Chunk not found.", status_code=404)

        serializer = DocumentChunkSerializer(chunk)
        return success_response(
            data=serializer.data,
            message="Chunk retrieved.",
            meta={"document_id": doc_id, "chunk_id": chunk_id},
        )
