"""
ScriptLab AI Models
====================
Models for document intelligence, RAG, and chat sessions.
"""

from django.db import models
from django.conf import settings


class Document(models.Model):
    """
    Uploaded reference document for RAG-powered Q&A.
    Supports PDFs, DOCX files, and plain text pastes.
    Parsed asynchronously via post_save signal.
    """

    SOURCE_TYPE_CHOICES = [
        ("pdf", "PDF"),
        ("docx", "DOCX"),
        ("text", "Plain Text"),
        ("url", "URL"),
        ("paste", "Pasted Text"),
    ]

    PARSE_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("ready", "Ready"),
        ("failed", "Failed"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    title = models.CharField(max_length=300)
    source_type = models.CharField(max_length=10, choices=SOURCE_TYPE_CHOICES, default="text")
    file = models.FileField(
        upload_to="documents/",
        null=True,
        blank=True,
        help_text="Uploaded PDF or DOCX file",
    )
    source_url = models.URLField(blank=True, help_text="URL source if source_type is 'url'")
    raw_text = models.TextField(blank=True, help_text="Raw extracted text content")
    parse_status = models.CharField(
        max_length=15,
        choices=PARSE_STATUS_CHOICES,
        default="pending",
    )
    parse_error = models.TextField(blank=True, help_text="Error message if parsing failed")
    chunk_count = models.IntegerField(default=0, help_text="Number of text chunks indexed")
    domain_tags = models.JSONField(
        default=list,
        blank=True,
        help_text="AI-extracted content classification tags",
    )
    ai_summary = models.TextField(blank=True, help_text="AI-generated document summary")
    ai_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Full AI analysis: entities, topics, risk flags, action suggestions",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.title} ({self.get_source_type_display()}) — {self.parse_status}"


class DocumentChunk(models.Model):
    """
    Individual text chunk from a parsed Document.
    Stores TF-IDF vectors and keyword index for RAG retrieval.
    """

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    chunk_index = models.IntegerField(help_text="Sequential index of this chunk within the document")
    text = models.TextField(help_text="Raw text content of this chunk")
    char_offset = models.IntegerField(
        default=0,
        help_text="Character offset of this chunk in the original document",
    )
    section_title = models.CharField(
        max_length=300,
        blank=True,
        help_text="Section or heading this chunk belongs to",
    )
    token_estimate = models.IntegerField(
        default=0,
        help_text="Estimated token count for budget management",
    )
    tfidf_vector = models.JSONField(
        default=dict,
        blank=True,
        help_text="TF-IDF scores for top 30 terms in this chunk",
    )
    keyword_index = models.JSONField(
        default=list,
        blank=True,
        help_text="Sorted list of high-scoring keywords for fast lookup",
    )

    class Meta:
        verbose_name = "Document Chunk"
        verbose_name_plural = "Document Chunks"
        ordering = ["document", "chunk_index"]
        unique_together = [["document", "chunk_index"]]

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document.title}"


class ChatSession(models.Model):
    """
    A conversation session between a user and the AI co-author.
    Sessions can be general, document Q&A, screenplay assistant, or character coach.
    """

    SESSION_TYPE_CHOICES = [
        ("general", "General Assistance"),
        ("document_qa", "Document Q&A"),
        ("screenplay_assistant", "Screenplay Assistant"),
        ("character_coach", "Character Coach"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_sessions",
    )
    title = models.CharField(max_length=200, help_text="Auto-generated or user-set session title")
    session_type = models.CharField(
        max_length=25,
        choices=SESSION_TYPE_CHOICES,
        default="general",
    )
    pinned_document = models.ForeignKey(
        Document,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sessions",
        help_text="Primary reference document for document_qa sessions",
    )
    screenplay = models.ForeignKey(
        "screenplay.Screenplay",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chat_sessions",
        help_text="Active screenplay for screenplay_assistant sessions",
    )
    context_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Session analytics: total_tokens, message_count, retrieval_stats",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Chat Session"
        verbose_name_plural = "Chat Sessions"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.title} ({self.get_session_type_display()}) — {self.user.email}"


class ChatMessage(models.Model):
    """
    Individual message within a ChatSession.
    Stores AI response with sources, action buttons, and metadata.
    """

    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
        ("system", "System"),
    ]

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField(help_text="Message text content")
    token_count = models.IntegerField(
        default=0,
        help_text="Estimated token count for this message",
    )
    sources_used = models.JSONField(
        default=list,
        blank=True,
        help_text="RAG citations: [{rank, section_title, chunk_excerpt, chunk_id, relevance_score}]",
    )
    action_buttons = models.JSONField(
        default=list,
        blank=True,
        help_text="Actionable buttons: [{label, action_type, endpoint, method, payload}]",
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Intent classification, response format, processing metadata",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"
        ordering = ["created_at"]

    def __str__(self):
        content_preview = self.content[:60] + "..." if len(self.content) > 60 else self.content
        return f"[{self.role}] {content_preview}"
