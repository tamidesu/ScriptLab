"""
ScriptLab Screenplay Models
============================
Core domain models for screenplay authoring, collaboration, and versioning.
"""

from django.db import models
from django.conf import settings


class Screenplay(models.Model):
    """
    The primary creative entity in ScriptLab.
    A screenplay project with full metadata, AI analysis, and collaboration support.
    """

    GENRE_CHOICES = [
        ("drama", "Drama"),
        ("comedy", "Comedy"),
        ("thriller", "Thriller"),
        ("horror", "Horror"),
        ("sci_fi", "Sci-Fi"),
        ("romance", "Romance"),
        ("action", "Action"),
        ("documentary", "Documentary"),
        ("other", "Other"),
    ]

    TONE_CHOICES = [
        ("dark", "Dark"),
        ("light", "Light"),
        ("satirical", "Satirical"),
        ("grounded", "Grounded"),
        ("stylized", "Stylized"),
    ]

    STATUS_CHOICES = [
        ("development", "In Development"),
        ("first_draft", "First Draft"),
        ("revision", "Revision"),
        ("polish", "Polish"),
        ("locked", "Locked"),
    ]

    ACT_STRUCTURE_CHOICES = [
        ("three_act", "Three-Act Structure"),
        ("four_act", "Four-Act Structure"),
        ("six_act", "Six-Act Structure"),
        ("hero_journey", "Hero's Journey"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="screenplays",
        help_text="The primary screenwriter who owns this project",
    )
    collaborators = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="CollaboratorRole",
        related_name="collaborated_screenplays",
        blank=True,
    )

    title = models.CharField(max_length=300)
    logline = models.TextField(
        blank=True,
        help_text="One-sentence story premise (e.g., A struggling chef discovers that...",
    )
    genre = models.CharField(
        max_length=20,
        choices=GENRE_CHOICES,
        default="drama",
    )
    tone = models.CharField(
        max_length=20,
        choices=TONE_CHOICES,
        default="grounded",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="development",
    )
    target_pages = models.IntegerField(
        default=100,
        help_text="Target page count for the completed screenplay",
    )
    current_page_count = models.IntegerField(
        default=0,
        help_text="Auto-calculated current page count",
    )
    act_structure = models.CharField(
        max_length=20,
        choices=ACT_STRUCTURE_CHOICES,
        default="three_act",
    )

    # AI fields
    ai_summary = models.TextField(
        blank=True,
        help_text="AI-generated story summary (ambient, auto-updated)",
    )
    ai_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="AI analysis: pacing scores, story health, character count, etc.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Screenplay"
        verbose_name_plural = "Screenplays"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def get_story_health_score(self):
        """Returns story health score from AI metadata, or None."""
        return self.ai_metadata.get("story_logic", {}).get("story_health_score")


class Character(models.Model):
    """
    A character in a screenplay with voice profile and arc tracking.
    The voice profile is central to the AI Character Voice Analyzer feature.
    """

    ROLE_TYPE_CHOICES = [
        ("protagonist", "Protagonist"),
        ("antagonist", "Antagonist"),
        ("supporting", "Supporting"),
        ("minor", "Minor"),
        ("narrator", "Narrator"),
    ]

    screenplay = models.ForeignKey(
        Screenplay,
        on_delete=models.CASCADE,
        related_name="characters",
    )
    name = models.CharField(max_length=150)
    role_type = models.CharField(
        max_length=20,
        choices=ROLE_TYPE_CHOICES,
        default="supporting",
    )
    age = models.IntegerField(null=True, blank=True)
    backstory = models.TextField(
        blank=True,
        help_text="Character background, history, and formative experiences",
    )
    motivation = models.TextField(
        blank=True,
        help_text="What this character wants — their driving goal",
    )
    voice_description = models.TextField(
        blank=True,
        help_text="How they speak: formal/casual, verbose/terse, favorite phrases, accent, patterns",
    )
    arc_summary = models.TextField(
        blank=True,
        help_text="Where they start, how they change, where they end",
    )

    # Auto-updated statistics
    scene_count = models.IntegerField(
        default=0,
        help_text="Number of scenes this character appears in (auto-updated)",
    )

    # AI fields
    ai_summary = models.TextField(
        blank=True,
        help_text="AI-generated voice profile summary",
    )
    ai_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Voice fingerprint, consistency_score, sample_lines",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Character"
        verbose_name_plural = "Characters"
        ordering = ["name"]
        unique_together = [["screenplay", "name"]]

    def __str__(self):
        return f"{self.name} ({self.get_role_type_display()}) — {self.screenplay.title}"

    def update_scene_count(self):
        """Recalculates and saves scene_count."""
        count = self.scenes.count()
        Character.objects.filter(pk=self.pk).update(scene_count=count)
        self.scene_count = count


class Scene(models.Model):
    """
    A single scene in a screenplay.
    Includes full screenplay format content, AI analysis, and collaborative locking.
    """

    SCENE_TYPE_CHOICES = [
        ("dialogue", "Dialogue"),
        ("action", "Action"),
        ("montage", "Montage"),
        ("transition", "Transition"),
        ("intercut", "Intercut"),
    ]

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("in_review", "In Review"),
        ("approved", "Approved"),
        ("cut", "Cut"),
    ]

    ACT_CHOICES = [(1, "Act 1"), (2, "Act 2"), (3, "Act 3"), (4, "Act 4")]

    screenplay = models.ForeignKey(
        Screenplay,
        on_delete=models.CASCADE,
        related_name="scenes",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="authored_scenes",
    )

    scene_number = models.IntegerField(help_text="Scene number within the screenplay")
    act = models.IntegerField(
        choices=ACT_CHOICES,
        default=1,
        help_text="Which act this scene belongs to",
    )
    heading = models.CharField(
        max_length=300,
        help_text='Standard screenplay heading e.g. "INT. COFFEE SHOP - DAY"',
    )
    scene_type = models.CharField(
        max_length=20,
        choices=SCENE_TYPE_CHOICES,
        default="dialogue",
    )
    content = models.TextField(
        help_text="Full scene text in screenplay format",
    )
    synopsis = models.TextField(
        blank=True,
        help_text="Brief description of what happens in this scene",
    )

    # Characters appearing in this scene
    characters_in_scene = models.ManyToManyField(
        Character,
        blank=True,
        related_name="scenes",
    )

    page_estimate = models.IntegerField(
        default=1,
        help_text="Estimated page count for this scene",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    # Collaborative locking
    locked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="locked_scenes",
        help_text="User currently editing this scene (prevents simultaneous edits)",
    )

    # AI fields
    ai_summary = models.TextField(
        blank=True,
        help_text="AI-generated 2-sentence scene summary",
    )
    ai_metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="pacing_score, dialogue_ratio, character_consistency",
    )

    # Versioning
    version_number = models.IntegerField(
        default=1,
        help_text="Current version number of this scene",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Scene"
        verbose_name_plural = "Scenes"
        ordering = ["act", "scene_number"]
        unique_together = [["screenplay", "scene_number"]]

    def __str__(self):
        return f"Scene {self.scene_number} (Act {self.act}) — {self.heading}"

    def is_locked(self):
        return self.locked_by is not None

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update character scene counts when a scene is saved
        for character in self.characters_in_scene.all():
            character.update_scene_count()


class SceneVersion(models.Model):
    """
    Immutable snapshot of a Scene at a point in time.
    Supports collaborative voting and canonical version selection.
    """

    scene = models.ForeignKey(
        Scene,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
    )

    version_number = models.IntegerField()
    content = models.TextField(help_text="Full scene content at this version")
    change_summary = models.TextField(
        blank=True,
        help_text="What changed in this version vs the previous one",
    )
    votes = models.IntegerField(
        default=0,
        help_text="Collaborator votes for this version",
    )
    is_canonical = models.BooleanField(
        default=False,
        help_text="Whether this version is the official/accepted version",
    )

    # AI fields
    ai_summary = models.TextField(
        blank=True,
        help_text="AI-generated summary of changes in this version",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Scene Version"
        verbose_name_plural = "Scene Versions"
        ordering = ["-version_number"]
        unique_together = [["scene", "version_number"]]

    def __str__(self):
        return f"Version {self.version_number} of Scene {self.scene.scene_number}"


class CollaboratorRole(models.Model):
    """
    Through table for Screenplay-User many-to-many relationship.
    Defines the specific role a collaborator has on a screenplay.
    """

    ROLE_CHOICES = [
        ("co_author", "Co-Author"),
        ("editor", "Editor"),
        ("producer", "Producer"),
    ]

    screenplay = models.ForeignKey(
        Screenplay,
        on_delete=models.CASCADE,
        related_name="collaborator_roles",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="screenplay_roles",
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="co_author",
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Collaborator Role"
        verbose_name_plural = "Collaborator Roles"
        unique_together = [["screenplay", "user"]]
        ordering = ["joined_at"]

    def __str__(self):
        return f"{self.user.email} as {self.role} on {self.screenplay.title}"


class SceneNote(models.Model):
    """
    Structural, dialogue, character, or pacing notes attached to a scene.
    Used for collaborative review and AI flagging.
    """

    NOTE_TYPE_CHOICES = [
        ("structural", "Structural"),
        ("dialogue", "Dialogue"),
        ("character", "Character"),
        ("pacing", "Pacing"),
        ("continuity", "Continuity"),
        ("general", "General"),
    ]

    scene = models.ForeignKey(
        Scene,
        on_delete=models.CASCADE,
        related_name="notes",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
    )

    note_type = models.CharField(
        max_length=20,
        choices=NOTE_TYPE_CHOICES,
        default="general",
    )
    content = models.TextField()
    resolved = models.BooleanField(
        default=False,
        help_text="Whether this note has been addressed",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Scene Note"
        verbose_name_plural = "Scene Notes"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_note_type_display()} note on Scene {self.scene.scene_number}"
