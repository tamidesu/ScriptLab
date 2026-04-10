"""
ScriptLab Screenplay Serializers
==================================
Serializers for all screenplay domain models.
"""

from rest_framework import serializers
from .models import Screenplay, Character, Scene, SceneVersion, SceneNote, CollaboratorRole
from core.serializers import UserMinimalSerializer


class CollaboratorRoleSerializer(serializers.ModelSerializer):
    user = UserMinimalSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        required=False,
        queryset=__import__("core.models", fromlist=["CustomUser"]).CustomUser.objects.all(),
        source="user",
    )
    email = serializers.EmailField(write_only=True, required=False)

    class Meta:
        model = CollaboratorRole
        fields = ["id", "user", "user_id", "email", "role", "joined_at"]
        read_only_fields = ["id", "joined_at"]

    def validate_role(self, value):
        valid = [c[0] for c in CollaboratorRole.ROLE_CHOICES]
        if value not in valid:
            raise serializers.ValidationError(f"Role must be one of: {', '.join(valid)}")
        return value


class CharacterSerializer(serializers.ModelSerializer):
    """
    Full character serializer with voice profile fields.
    """

    screenplay_title = serializers.CharField(source="screenplay.title", read_only=True)
    voice_fingerprint = serializers.SerializerMethodField()
    consistency_score = serializers.SerializerMethodField()

    class Meta:
        model = Character
        fields = [
            "id",
            "screenplay",
            "screenplay_title",
            "name",
            "role_type",
            "age",
            "backstory",
            "motivation",
            "voice_description",
            "arc_summary",
            "scene_count",
            "ai_summary",
            "ai_metadata",
            "voice_fingerprint",
            "consistency_score",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "scene_count", "ai_summary", "ai_metadata",
            "voice_fingerprint", "consistency_score",
            "screenplay_title", "created_at", "updated_at",
        ]

    def get_voice_fingerprint(self, obj):
        return obj.ai_metadata.get("vocabulary_level"), obj.ai_metadata.get("sentence_style")

    def get_consistency_score(self, obj):
        return obj.ai_metadata.get("consistency_score")

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Character name cannot be empty.")
        return value.strip()

    def validate_age(self, value):
        if value is not None and (value < 0 or value > 200):
            raise serializers.ValidationError("Age must be between 0 and 200.")
        return value


class CharacterMinimalSerializer(serializers.ModelSerializer):
    """Compact character representation for nested use."""

    class Meta:
        model = Character
        fields = ["id", "name", "role_type", "scene_count"]


class SceneNoteSerializer(serializers.ModelSerializer):
    author = UserMinimalSerializer(read_only=True)

    class Meta:
        model = SceneNote
        fields = [
            "id",
            "scene",
            "author",
            "note_type",
            "content",
            "resolved",
            "created_at",
        ]
        read_only_fields = ["id", "author", "created_at"]

    def validate_content(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Note content cannot be empty.")
        return value.strip()


class SceneVersionSerializer(serializers.ModelSerializer):
    author = UserMinimalSerializer(read_only=True)

    class Meta:
        model = SceneVersion
        fields = [
            "id",
            "scene",
            "author",
            "version_number",
            "content",
            "change_summary",
            "votes",
            "is_canonical",
            "ai_summary",
            "created_at",
        ]
        read_only_fields = [
            "id", "author", "version_number", "votes",
            "ai_summary", "created_at",
        ]


class SceneListSerializer(serializers.ModelSerializer):
    """Compact scene representation for list views."""

    author = UserMinimalSerializer(read_only=True)
    is_locked = serializers.BooleanField(source="locked_by_id", read_only=True)
    character_names = serializers.SerializerMethodField()

    class Meta:
        model = Scene
        fields = [
            "id",
            "screenplay",
            "scene_number",
            "act",
            "heading",
            "scene_type",
            "status",
            "author",
            "page_estimate",
            "version_number",
            "is_locked",
            "synopsis",
            "ai_summary",
            "character_names",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "author", "version_number", "ai_summary",
            "character_names", "created_at", "updated_at",
        ]

    def get_character_names(self, obj):
        return list(obj.characters_in_scene.values_list("name", flat=True))

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # is_locked should be a proper boolean
        data["is_locked"] = instance.locked_by_id is not None
        return data


class SceneDetailSerializer(serializers.ModelSerializer):
    """Full scene representation with nested versions and notes."""

    author = UserMinimalSerializer(read_only=True)
    locked_by = UserMinimalSerializer(read_only=True)
    characters_in_scene = CharacterMinimalSerializer(many=True, read_only=True)
    versions = SceneVersionSerializer(many=True, read_only=True)
    notes = SceneNoteSerializer(many=True, read_only=True)
    note_count = serializers.SerializerMethodField()
    unresolved_note_count = serializers.SerializerMethodField()
    is_locked = serializers.SerializerMethodField()

    class Meta:
        model = Scene
        fields = [
            "id",
            "screenplay",
            "scene_number",
            "act",
            "heading",
            "scene_type",
            "content",
            "synopsis",
            "status",
            "author",
            "locked_by",
            "is_locked",
            "page_estimate",
            "version_number",
            "characters_in_scene",
            "ai_summary",
            "ai_metadata",
            "versions",
            "notes",
            "note_count",
            "unresolved_note_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "author", "version_number", "ai_summary", "ai_metadata",
            "locked_by", "is_locked", "versions", "notes",
            "note_count", "unresolved_note_count",
            "created_at", "updated_at",
        ]

    def get_is_locked(self, obj):
        return obj.locked_by_id is not None

    def get_note_count(self, obj):
        return obj.notes.count()

    def get_unresolved_note_count(self, obj):
        return obj.notes.filter(resolved=False).count()


class SceneCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating scenes."""

    character_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Character.objects.all(),
        write_only=True,
        source="characters_in_scene",
        required=False,
    )

    class Meta:
        model = Scene
        fields = [
            "id",
            "screenplay",
            "scene_number",
            "act",
            "heading",
            "scene_type",
            "content",
            "synopsis",
            "status",
            "page_estimate",
            "character_ids",
        ]
        read_only_fields = ["id"]

    def validate_heading(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Scene heading cannot be empty.")
        return value.strip().upper()

    def validate_scene_number(self, value):
        if value < 1:
            raise serializers.ValidationError("Scene number must be at least 1.")
        return value

    def validate_page_estimate(self, value):
        if value < 1:
            raise serializers.ValidationError("Page estimate must be at least 1.")
        return value

    def validate(self, attrs):
        screenplay = attrs.get("screenplay")
        scene_number = attrs.get("scene_number")
        instance = self.instance

        if screenplay and scene_number:
            qs = Scene.objects.filter(screenplay=screenplay, scene_number=scene_number)
            if instance:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"scene_number": f"Scene number {scene_number} already exists in this screenplay."}
                )
        return attrs

    def create(self, validated_data):
        characters = validated_data.pop("characters_in_scene", [])
        scene = Scene.objects.create(**validated_data)
        if characters:
            scene.characters_in_scene.set(characters)
        return scene

    def update(self, instance, validated_data):
        characters = validated_data.pop("characters_in_scene", None)

        # Auto-increment version on content change
        if "content" in validated_data and validated_data["content"] != instance.content:
            # Create a version snapshot before updating
            SceneVersion.objects.create(
                scene=instance,
                author=self.context["request"].user if "request" in self.context else None,
                version_number=instance.version_number,
                content=instance.content,
                change_summary="Auto-saved version before edit",
            )
            validated_data["version_number"] = instance.version_number + 1

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if characters is not None:
            instance.characters_in_scene.set(characters)

        return instance


class ScreenplayListSerializer(serializers.ModelSerializer):
    """Compact screenplay representation for list views."""

    owner = UserMinimalSerializer(read_only=True)
    scene_count = serializers.SerializerMethodField()
    character_count = serializers.SerializerMethodField()
    collaborator_count = serializers.SerializerMethodField()
    completion_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Screenplay
        fields = [
            "id",
            "title",
            "logline",
            "genre",
            "tone",
            "status",
            "act_structure",
            "current_page_count",
            "target_pages",
            "completion_percentage",
            "scene_count",
            "character_count",
            "collaborator_count",
            "owner",
            "ai_summary",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "owner", "current_page_count", "ai_summary",
            "scene_count", "character_count", "collaborator_count",
            "completion_percentage", "created_at", "updated_at",
        ]

    def get_scene_count(self, obj):
        return obj.scenes.count()

    def get_character_count(self, obj):
        return obj.characters.count()

    def get_collaborator_count(self, obj):
        return obj.collaborator_roles.count()

    def get_completion_percentage(self, obj):
        if obj.target_pages == 0:
            return 0
        return min(100, int((obj.current_page_count / obj.target_pages) * 100))


class ScreenplayDetailSerializer(serializers.ModelSerializer):
    """Full screenplay representation with nested data."""

    owner = UserMinimalSerializer(read_only=True)
    collaborators = serializers.SerializerMethodField()
    characters = CharacterMinimalSerializer(many=True, read_only=True)
    scene_count = serializers.SerializerMethodField()
    completion_percentage = serializers.SerializerMethodField()
    recent_scenes = serializers.SerializerMethodField()

    class Meta:
        model = Screenplay
        fields = [
            "id",
            "title",
            "logline",
            "genre",
            "tone",
            "status",
            "act_structure",
            "current_page_count",
            "target_pages",
            "completion_percentage",
            "owner",
            "collaborators",
            "characters",
            "scene_count",
            "recent_scenes",
            "ai_summary",
            "ai_metadata",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "owner", "current_page_count", "ai_summary", "ai_metadata",
            "collaborators", "characters", "scene_count", "recent_scenes",
            "completion_percentage", "created_at", "updated_at",
        ]

    def get_collaborators(self, obj):
        return CollaboratorRoleSerializer(
            obj.collaborator_roles.select_related("user").all(),
            many=True,
        ).data

    def get_scene_count(self, obj):
        return obj.scenes.count()

    def get_completion_percentage(self, obj):
        if obj.target_pages == 0:
            return 0
        return min(100, int((obj.current_page_count / obj.target_pages) * 100))

    def get_recent_scenes(self, obj):
        recent = obj.scenes.order_by("act", "scene_number")[:5]
        return SceneListSerializer(recent, many=True).data


class ScreenplayCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating screenplays."""

    class Meta:
        model = Screenplay
        fields = [
            "id",
            "title",
            "logline",
            "genre",
            "tone",
            "status",
            "act_structure",
            "target_pages",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Screenplay title cannot be empty.")
        return value.strip()

    def validate_target_pages(self, value):
        if value < 1 or value > 500:
            raise serializers.ValidationError("Target pages must be between 1 and 500.")
        return value

    def validate_logline(self, value):
        if value and len(value) > 500:
            raise serializers.ValidationError("Logline must be under 500 characters.")
        return value

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)
