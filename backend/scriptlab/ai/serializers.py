"""
ScriptLab AI Serializers
=========================
Serializers for AI models and request/response payloads.
"""

from rest_framework import serializers
from .models import Document, DocumentChunk, ChatSession, ChatMessage
from core.serializers import UserMinimalSerializer


class DocumentSerializer(serializers.ModelSerializer):
    """
    Full document serializer for list and detail views.
    """

    owner = UserMinimalSerializer(read_only=True)
    domain_tags_display = serializers.SerializerMethodField()
    parse_status_display = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            "id",
            "owner",
            "title",
            "source_type",
            "file",
            "source_url",
            "parse_status",
            "parse_status_display",
            "parse_error",
            "chunk_count",
            "domain_tags",
            "domain_tags_display",
            "ai_summary",
            "ai_metadata",
            "uploaded_at",
        ]
        read_only_fields = [
            "id", "owner", "parse_status", "parse_error",
            "chunk_count", "ai_summary", "ai_metadata",
            "domain_tags", "domain_tags_display", "parse_status_display",
            "uploaded_at",
        ]

    def get_domain_tags_display(self, obj):
        return obj.domain_tags or []

    def get_parse_status_display(self, obj):
        return obj.get_parse_status_display()


class DocumentUploadSerializer(serializers.ModelSerializer):
    """
    Serializer for file upload POST requests.
    Handles both file uploads and text pastes.
    """

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "source_type",
            "file",
            "source_url",
            "raw_text",
        ]
        extra_kwargs = {
            "file": {"required": False},
            "source_url": {"required": False},
            "raw_text": {"required": False},
        }

    def validate(self, attrs):
        source_type = attrs.get("source_type", "text")
        file = attrs.get("file")
        source_url = attrs.get("source_url", "")
        raw_text = attrs.get("raw_text", "")

        if source_type == "pdf" and not file:
            raise serializers.ValidationError({"file": "A PDF file is required for source_type='pdf'."})
        if source_type == "docx" and not file:
            raise serializers.ValidationError({"file": "A DOCX file is required for source_type='docx'."})
        if source_type == "url" and not source_url:
            raise serializers.ValidationError({"source_url": "A URL is required for source_type='url'."})
        if source_type in ("text", "paste") and not raw_text:
            raise serializers.ValidationError({"raw_text": "Text content is required for source_type='text' or 'paste'."})

        return attrs

    def validate_title(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Document title cannot be empty.")
        return value.strip()

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        validated_data["parse_status"] = "pending"
        return super().create(validated_data)


class DocumentChunkSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for document chunks.
    Used for the scroll_to_chunk action button and chunk listing.
    """

    class Meta:
        model = DocumentChunk
        fields = [
            "id",
            "document",
            "chunk_index",
            "text",
            "char_offset",
            "section_title",
            "token_estimate",
            "keyword_index",
        ]
        read_only_fields = [
            "id", "document", "chunk_index", "text",
            "char_offset", "section_title", "token_estimate",
            "keyword_index",
        ]


class ChatMessageSerializer(serializers.ModelSerializer):
    """
    Serializer for chat messages with sources and action buttons.
    """

    intent = serializers.SerializerMethodField()
    format = serializers.SerializerMethodField()

    class Meta:
        model = ChatMessage
        fields = [
            "id",
            "session",
            "role",
            "content",
            "token_count",
            "sources_used",
            "action_buttons",
            "intent",
            "format",
            "metadata",
            "created_at",
        ]
        read_only_fields = [
            "id", "session", "role", "content", "token_count",
            "sources_used", "action_buttons", "intent", "format",
            "metadata", "created_at",
        ]

    def get_intent(self, obj):
        return obj.metadata.get("intent") if obj.metadata else None

    def get_format(self, obj):
        return obj.metadata.get("format") if obj.metadata else None


class ChatSessionSerializer(serializers.ModelSerializer):
    """
    Full session serializer with message count.
    """

    user = UserMinimalSerializer(read_only=True)
    message_count = serializers.SerializerMethodField()
    total_tokens = serializers.SerializerMethodField()
    pinned_document_title = serializers.SerializerMethodField()
    screenplay_title = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = [
            "id",
            "user",
            "title",
            "session_type",
            "pinned_document",
            "pinned_document_title",
            "screenplay",
            "screenplay_title",
            "message_count",
            "total_tokens",
            "context_metadata",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "user", "message_count", "total_tokens",
            "pinned_document_title", "screenplay_title",
            "created_at", "updated_at",
        ]

    def get_message_count(self, obj):
        return obj.messages.count()

    def get_total_tokens(self, obj):
        return (obj.context_metadata or {}).get("total_tokens", 0)

    def get_pinned_document_title(self, obj):
        return obj.pinned_document.title if obj.pinned_document else None

    def get_screenplay_title(self, obj):
        return obj.screenplay.title if obj.screenplay else None


class ChatSessionCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a new chat session.
    """

    class Meta:
        model = ChatSession
        fields = [
            "id",
            "title",
            "session_type",
            "pinned_document",
            "screenplay",
        ]
        extra_kwargs = {
            "pinned_document": {"required": False},
            "screenplay": {"required": False},
        }

    def validate_title(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Session title cannot be empty.")
        return value.strip()

    def validate(self, attrs):
        session_type = attrs.get("session_type", "general")
        if session_type == "document_qa" and not attrs.get("pinned_document"):
            raise serializers.ValidationError(
                {"pinned_document": "A pinned_document is required for document_qa sessions."}
            )
        if session_type == "screenplay_assistant" and not attrs.get("screenplay"):
            raise serializers.ValidationError(
                {"screenplay": "A screenplay is required for screenplay_assistant sessions."}
            )
        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class ChatRequestSerializer(serializers.Serializer):
    """
    Request payload for sending a chat message.
    """

    user_message = serializers.CharField(required=True, max_length=2000)
    options = serializers.DictField(
        child=serializers.JSONField(),
        required=False,
        default=dict,
        help_text="Optional context overrides: screenplay_id, scene_id, character_id",
    )

    def validate_user_message(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Message cannot be empty.")
        return value.strip()


class CharacterVoiceCheckSerializer(serializers.Serializer):
    """
    Request payload for character voice check.
    """

    character_id = serializers.IntegerField(required=True)
    scene_content = serializers.CharField(required=True, max_length=5000)

    def validate_scene_content(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Scene content cannot be empty.")
        if len(value.strip()) < 20:
            raise serializers.ValidationError("Scene content is too short for analysis.")
        return value.strip()


class DocumentAnalysisSerializer(serializers.Serializer):
    """
    Response serializer for document analysis results.
    """

    success = serializers.BooleanField()
    executive_summary = serializers.CharField(allow_blank=True, required=False)
    key_entities = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list,
    )
    main_topics = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )
    domain_tags = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )
    action_suggestions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )
    risk_flags = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list,
    )
