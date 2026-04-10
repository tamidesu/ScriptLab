"""
ScriptLab AI Admin
===================
Full admin for AI models: Document, DocumentChunk, ChatSession, ChatMessage.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Document, DocumentChunk, ChatSession, ChatMessage


class DocumentChunkInline(admin.TabularInline):
    """Inline document chunks for Document admin."""
    model = DocumentChunk
    extra = 0
    fields = ["chunk_index", "section_title", "token_estimate", "text_preview"]
    readonly_fields = ["chunk_index", "section_title", "token_estimate", "text_preview"]
    show_change_link = True
    max_num = 20

    def text_preview(self, obj):
        preview = obj.text[:80] + "..." if len(obj.text) > 80 else obj.text
        return format_html('<span style="font-family: monospace; font-size: 11px;">{}</span>', preview)
    text_preview.short_description = "Text Preview"


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "owner",
        "source_type",
        "parse_status_badge",
        "chunk_count",
        "domain_tags_display",
        "uploaded_at",
    ]
    list_filter = ["source_type", "parse_status", "uploaded_at"]
    search_fields = ["title", "owner__email", "ai_summary", "raw_text"]
    ordering = ["-uploaded_at"]
    readonly_fields = [
        "parse_status", "parse_error", "chunk_count",
        "ai_summary", "ai_metadata", "domain_tags",
        "uploaded_at",
    ]
    list_per_page = 25
    date_hierarchy = "uploaded_at"

    fieldsets = (
        (
            "Document Info",
            {
                "fields": ("owner", "title", "source_type", "file", "source_url"),
                "classes": ("wide",),
            },
        ),
        (
            "Content",
            {
                "fields": ("raw_text",),
                "classes": ("wide",),
            },
        ),
        (
            "Parse Status",
            {
                "fields": ("parse_status", "parse_error", "chunk_count"),
                "classes": ("wide",),
            },
        ),
        (
            "AI Analysis",
            {
                "fields": ("ai_summary", "domain_tags", "ai_metadata"),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("uploaded_at",),
                "classes": ("collapse",),
            },
        ),
    )

    inlines = [DocumentChunkInline]

    def parse_status_badge(self, obj):
        colors = {
            "pending": "#6c757d",
            "processing": "#ffc107",
            "ready": "#28a745",
            "failed": "#dc3545",
        }
        color = colors.get(obj.parse_status, "#6c757d")
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_parse_status_display(),
        )
    parse_status_badge.short_description = "Parse Status"

    def domain_tags_display(self, obj):
        tags = obj.domain_tags or []
        if not tags:
            return format_html('<span style="color: #888;">No tags</span>')
        tag_html = " ".join([
            f'<span style="background: #007bff; color: white; padding: 2px 6px; border-radius: 3px; font-size: 11px;">{t}</span>'
            for t in tags[:5]
        ])
        return format_html(tag_html)
    domain_tags_display.short_description = "Tags"


@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = [
        "document",
        "chunk_index",
        "section_title",
        "token_estimate",
        "keyword_count",
    ]
    list_filter = ["document__source_type"]
    search_fields = ["document__title", "text", "section_title"]
    ordering = ["document", "chunk_index"]
    readonly_fields = ["tfidf_vector", "keyword_index"]
    list_per_page = 50

    fieldsets = (
        (
            "Chunk Info",
            {
                "fields": ("document", "chunk_index", "section_title", "char_offset", "token_estimate"),
                "classes": ("wide",),
            },
        ),
        (
            "Content",
            {
                "fields": ("text",),
                "classes": ("wide",),
            },
        ),
        (
            "TF-IDF Index",
            {
                "fields": ("tfidf_vector", "keyword_index"),
                "classes": ("collapse",),
            },
        ),
    )

    def keyword_count(self, obj):
        return len(obj.keyword_index or [])
    keyword_count.short_description = "Keywords"


class ChatMessageInline(admin.TabularInline):
    """Inline messages for ChatSession admin."""
    model = ChatMessage
    extra = 0
    fields = ["role", "token_count", "content_preview", "created_at"]
    readonly_fields = ["role", "token_count", "content_preview", "created_at"]
    show_change_link = True
    max_num = 20

    def content_preview(self, obj):
        preview = obj.content[:80] + "..." if len(obj.content) > 80 else obj.content
        return format_html('<span style="font-size: 11px;">{}</span>', preview)
    content_preview.short_description = "Preview"


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "user",
        "session_type",
        "pinned_document",
        "screenplay",
        "message_count",
        "total_tokens",
        "created_at",
        "updated_at",
    ]
    list_filter = ["session_type", "created_at"]
    search_fields = ["title", "user__email", "pinned_document__title"]
    ordering = ["-updated_at"]
    readonly_fields = ["created_at", "updated_at", "context_metadata"]
    list_per_page = 25

    fieldsets = (
        (
            "Session Info",
            {
                "fields": ("user", "title", "session_type"),
                "classes": ("wide",),
            },
        ),
        (
            "Context",
            {
                "fields": ("pinned_document", "screenplay"),
                "classes": ("wide",),
            },
        ),
        (
            "Metadata",
            {
                "fields": ("context_metadata",),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    inlines = [ChatMessageInline]

    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = "Messages"

    def total_tokens(self, obj):
        meta = obj.context_metadata or {}
        tokens = meta.get("total_tokens", 0)
        return f"{tokens:,}"
    total_tokens.short_description = "Total Tokens"


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = [
        "session",
        "role",
        "token_count",
        "has_sources",
        "has_action_buttons",
        "created_at",
    ]
    list_filter = ["role", "created_at"]
    search_fields = ["content", "session__title", "session__user__email"]
    ordering = ["-created_at"]
    readonly_fields = ["created_at", "sources_used", "action_buttons", "metadata"]
    list_per_page = 50

    fieldsets = (
        (
            "Message",
            {
                "fields": ("session", "role", "content", "token_count"),
                "classes": ("wide",),
            },
        ),
        (
            "AI Response Data",
            {
                "fields": ("sources_used", "action_buttons", "metadata"),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at",),
                "classes": ("collapse",),
            },
        ),
    )

    def has_sources(self, obj):
        return bool(obj.sources_used)
    has_sources.boolean = True
    has_sources.short_description = "Sources"

    def has_action_buttons(self, obj):
        return bool(obj.action_buttons)
    has_action_buttons.boolean = True
    has_action_buttons.short_description = "Actions"
