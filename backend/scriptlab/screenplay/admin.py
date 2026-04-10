"""
ScriptLab Screenplay Admin
===========================
Full Jazzmin-enhanced admin for screenplay models.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Screenplay, Character, Scene, SceneVersion, SceneNote, CollaboratorRole


class SceneInline(admin.TabularInline):
    """Inline scenes for Screenplay admin."""
    model = Scene
    extra = 0
    fields = ["scene_number", "act", "heading", "scene_type", "status", "page_estimate", "author"]
    readonly_fields = ["scene_number", "created_at"]
    show_change_link = True
    max_num = 20


class CharacterInline(admin.TabularInline):
    """Inline characters for Screenplay admin."""
    model = Character
    extra = 0
    fields = ["name", "role_type", "age", "scene_count"]
    readonly_fields = ["scene_count"]
    show_change_link = True
    max_num = 20


class CollaboratorRoleInline(admin.TabularInline):
    """Inline collaborator roles for Screenplay admin."""
    model = CollaboratorRole
    extra = 0
    fields = ["user", "role", "joined_at"]
    readonly_fields = ["joined_at"]


@admin.register(Screenplay)
class ScreenplayAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "owner",
        "genre",
        "tone",
        "status",
        "current_page_count",
        "target_pages",
        "act_structure",
        "story_health_badge",
        "created_at",
    ]
    list_filter = ["genre", "tone", "status", "act_structure", "created_at"]
    search_fields = ["title", "logline", "owner__email"]
    ordering = ["-updated_at"]
    readonly_fields = ["created_at", "updated_at", "current_page_count", "ai_summary"]
    list_per_page = 25
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Story Identity",
            {
                "fields": ("title", "logline", "owner"),
                "classes": ("wide",),
            },
        ),
        (
            "Genre & Tone",
            {
                "fields": ("genre", "tone", "act_structure"),
                "classes": ("wide",),
            },
        ),
        (
            "Production Status",
            {
                "fields": ("status", "target_pages", "current_page_count"),
                "classes": ("wide",),
            },
        ),
        (
            "AI Analysis",
            {
                "fields": ("ai_summary", "ai_metadata"),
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

    inlines = [CollaboratorRoleInline, CharacterInline, SceneInline]

    def story_health_badge(self, obj):
        score = obj.get_story_health_score()
        if score is None:
            return format_html('<span style="color: #888;">Not analyzed</span>')
        pct = int(score * 100)
        if pct >= 80:
            color = "#28a745"
        elif pct >= 60:
            color = "#ffc107"
        else:
            color = "#dc3545"
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}%</span>',
            color,
            pct,
        )
    story_health_badge.short_description = "Story Health"


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "screenplay",
        "role_type",
        "age",
        "scene_count",
        "has_voice_profile",
        "created_at",
    ]
    list_filter = ["role_type", "screenplay__genre", "created_at"]
    search_fields = ["name", "screenplay__title", "voice_description", "motivation"]
    ordering = ["screenplay", "name"]
    readonly_fields = ["scene_count", "created_at", "updated_at", "ai_summary"]
    list_per_page = 25

    fieldsets = (
        (
            "Identity",
            {
                "fields": ("screenplay", "name", "role_type", "age"),
                "classes": ("wide",),
            },
        ),
        (
            "Character Depth",
            {
                "fields": ("backstory", "motivation", "arc_summary"),
                "classes": ("wide",),
            },
        ),
        (
            "Voice Profile",
            {
                "fields": ("voice_description", "scene_count"),
                "classes": ("wide",),
            },
        ),
        (
            "AI Analysis",
            {
                "fields": ("ai_summary", "ai_metadata"),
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

    def has_voice_profile(self, obj):
        has = bool(obj.voice_description or obj.ai_summary)
        icon = "✓" if has else "✗"
        color = "#28a745" if has else "#dc3545"
        return format_html('<span style="color: {}; font-size: 16px;">{}</span>', color, icon)
    has_voice_profile.short_description = "Voice Profile"


class SceneNoteInline(admin.TabularInline):
    """Inline notes for Scene admin."""
    model = SceneNote
    extra = 0
    fields = ["note_type", "author", "content", "resolved"]
    readonly_fields = ["created_at"]


class SceneVersionInline(admin.TabularInline):
    """Inline versions for Scene admin."""
    model = SceneVersion
    extra = 0
    fields = ["version_number", "author", "change_summary", "votes", "is_canonical"]
    readonly_fields = ["version_number", "created_at"]
    show_change_link = True


@admin.register(Scene)
class SceneAdmin(admin.ModelAdmin):
    list_display = [
        "scene_number",
        "screenplay",
        "heading",
        "act",
        "scene_type",
        "status",
        "author",
        "version_number",
        "page_estimate",
        "is_locked_display",
        "created_at",
    ]
    list_filter = [
        "act",
        "scene_type",
        "status",
        "screenplay__genre",
        "created_at",
    ]
    search_fields = [
        "heading",
        "synopsis",
        "content",
        "screenplay__title",
        "author__email",
    ]
    ordering = ["screenplay", "act", "scene_number"]
    readonly_fields = ["version_number", "created_at", "updated_at", "ai_summary"]
    list_per_page = 25
    filter_horizontal = ["characters_in_scene"]

    fieldsets = (
        (
            "Scene Identity",
            {
                "fields": ("screenplay", "scene_number", "act", "heading", "scene_type"),
                "classes": ("wide",),
            },
        ),
        (
            "Content",
            {
                "fields": ("content", "synopsis"),
                "classes": ("wide",),
            },
        ),
        (
            "Production",
            {
                "fields": ("status", "author", "locked_by", "page_estimate", "version_number"),
                "classes": ("wide",),
            },
        ),
        (
            "Cast",
            {
                "fields": ("characters_in_scene",),
                "classes": ("wide",),
            },
        ),
        (
            "AI Analysis",
            {
                "fields": ("ai_summary", "ai_metadata"),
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

    inlines = [SceneVersionInline, SceneNoteInline]

    def is_locked_display(self, obj):
        if obj.locked_by:
            return format_html(
                '<span style="color: #dc3545;">Locked by {}</span>',
                obj.locked_by.email,
            )
        return format_html('<span style="color: #28a745;">Open</span>')
    is_locked_display.short_description = "Lock Status"


@admin.register(SceneVersion)
class SceneVersionAdmin(admin.ModelAdmin):
    list_display = [
        "scene",
        "version_number",
        "author",
        "votes",
        "is_canonical",
        "created_at",
    ]
    list_filter = ["is_canonical", "created_at"]
    search_fields = ["scene__heading", "author__email", "change_summary"]
    ordering = ["-created_at"]
    readonly_fields = ["created_at"]
    list_per_page = 25

    fieldsets = (
        (
            "Version Info",
            {
                "fields": ("scene", "version_number", "author", "change_summary"),
                "classes": ("wide",),
            },
        ),
        (
            "Content",
            {
                "fields": ("content",),
                "classes": ("wide",),
            },
        ),
        (
            "Status",
            {
                "fields": ("votes", "is_canonical", "ai_summary"),
                "classes": ("wide",),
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


@admin.register(SceneNote)
class SceneNoteAdmin(admin.ModelAdmin):
    list_display = ["scene", "note_type", "author", "resolved", "created_at"]
    list_filter = ["note_type", "resolved", "created_at"]
    search_fields = ["content", "author__email", "scene__heading"]
    ordering = ["-created_at"]
    readonly_fields = ["created_at"]
    list_per_page = 25


@admin.register(CollaboratorRole)
class CollaboratorRoleAdmin(admin.ModelAdmin):
    list_display = ["user", "screenplay", "role", "joined_at"]
    list_filter = ["role", "joined_at"]
    search_fields = ["user__email", "screenplay__title"]
    ordering = ["-joined_at"]
    readonly_fields = ["joined_at"]
    list_per_page = 25
