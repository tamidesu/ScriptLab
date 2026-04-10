"""
ScriptLab Screenplay Views
============================
ViewSets for all screenplay domain models.
Standardized response format: {"success": bool, "data": ..., "message": str, "meta": {...}}
"""

import logging
from django.db.models import Q
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import Screenplay, Character, Scene, SceneVersion, SceneNote, CollaboratorRole
from .serializers import (
    ScreenplayListSerializer,
    ScreenplayDetailSerializer,
    ScreenplayCreateSerializer,
    CharacterSerializer,
    SceneListSerializer,
    SceneDetailSerializer,
    SceneCreateSerializer,
    SceneVersionSerializer,
    SceneNoteSerializer,
    CollaboratorRoleSerializer,
)
from core.permissions import IsOwnerOrCollaborator

logger = logging.getLogger(__name__)


def success_response(data=None, message="Success", meta=None, status_code=200):
    return Response(
        {
            "success": True,
            "data": data,
            "message": message,
            "meta": meta or {},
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
        })


class ScreenplayViewSet(viewsets.ModelViewSet):
    """
    CRUD ViewSet for Screenplay model.
    Scoped to user's owned and collaborated screenplays.
    """

    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "logline", "owner__email"]
    ordering_fields = ["created_at", "updated_at", "title", "status"]
    ordering = ["-updated_at"]

    def get_queryset(self):
        user = self.request.user
        qs = Screenplay.objects.filter(
            Q(owner=user) | Q(collaborators=user)
        ).distinct().select_related("owner")

        # Filter by status
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        # Filter by genre
        genre_filter = self.request.query_params.get("genre")
        if genre_filter:
            qs = qs.filter(genre=genre_filter)

        return qs

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return ScreenplayCreateSerializer
        if self.action == "retrieve":
            return ScreenplayDetailSerializer
        return ScreenplayListSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return success_response(
            data=serializer.data,
            message="Screenplays retrieved successfully.",
            meta={"count": queryset.count()},
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(
            data=serializer.data,
            message="Screenplay retrieved successfully.",
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Screenplay creation failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        screenplay = serializer.save()
        detail_serializer = ScreenplayDetailSerializer(screenplay)
        return success_response(
            data=detail_serializer.data,
            message=f'Screenplay "{screenplay.title}" created successfully.',
            status_code=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Screenplay update failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        screenplay = serializer.save()
        detail_serializer = ScreenplayDetailSerializer(screenplay)
        return success_response(
            data=detail_serializer.data,
            message="Screenplay updated successfully.",
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.owner != request.user:
            return error_response(
                message="Only the owner can delete a screenplay.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        title = instance.title
        instance.delete()
        return success_response(
            data=None,
            message=f'Screenplay "{title}" deleted successfully.',
        )

    @action(detail=True, methods=["get", "post"], url_path="collaborators")
    def collaborators(self, request, pk=None):
        """GET: list collaborators. POST: add a new collaborator."""
        screenplay = self.get_object()

        if request.method == "GET":
            roles = screenplay.collaborator_roles.select_related("user").all()
            serializer = CollaboratorRoleSerializer(roles, many=True)
            return success_response(
                data=serializer.data,
                message="Collaborators retrieved successfully.",
                meta={"count": roles.count()},
            )

        if screenplay.owner != request.user:
            return error_response(
                message="Only the owner can add collaborators.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        data = {**request.data, "screenplay": screenplay.id}
        serializer = CollaboratorRoleSerializer(data=data)
        if not serializer.is_valid():
            return error_response(errors=serializer.errors, message="Failed to add collaborator.")

        # Look up user by email if provided, else user_id
        email = serializer.validated_data.get("email")
        user = serializer.validated_data.get("user")

        if email:
            from core.models import CustomUser
            try:
                user = CustomUser.objects.get(email=email)
            except CustomUser.DoesNotExist:
                return error_response(message=f"No user found with email: {email}")

        if not user:
            return error_response(message="User ID or Email is required.")

        if CollaboratorRole.objects.filter(screenplay=screenplay, user=user).exists():
            return error_response(message="This user is already a collaborator.")

        role = CollaboratorRole.objects.create(
            screenplay=screenplay,
            user=user,
            role=serializer.validated_data["role"],
        )
        return success_response(
            data=CollaboratorRoleSerializer(role).data,
            message="Collaborator added successfully.",
            status_code=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["get"], url_path="scenes")
    def scenes(self, request, pk=None):
        """GET all scenes for a screenplay with filtering."""
        screenplay = self.get_object()
        scenes = screenplay.scenes.select_related("author").prefetch_related("characters_in_scene")

        # Filter
        act = request.query_params.get("act")
        scene_type = request.query_params.get("scene_type")
        scene_status = request.query_params.get("status")

        if act:
            scenes = scenes.filter(act=act)
        if scene_type:
            scenes = scenes.filter(scene_type=scene_type)
        if scene_status:
            scenes = scenes.filter(status=scene_status)

        scenes = scenes.order_by("act", "scene_number")
        serializer = SceneListSerializer(scenes, many=True)
        return success_response(
            data=serializer.data,
            message="Scenes retrieved successfully.",
            meta={"count": scenes.count()},
        )

    @action(detail=True, methods=["get"], url_path="characters")
    def characters(self, request, pk=None):
        """GET all characters for a screenplay."""
        screenplay = self.get_object()
        characters = screenplay.characters.all().order_by("name")
        serializer = CharacterSerializer(characters, many=True)
        return success_response(
            data=serializer.data,
            message="Characters retrieved successfully.",
            meta={"count": characters.count()},
        )

    @action(detail=True, methods=["get"], url_path="story-health")
    def story_health(self, request, pk=None):
        """GET story health analysis from AI metadata."""
        screenplay = self.get_object()
        ai_meta = screenplay.ai_metadata or {}
        story_logic = ai_meta.get("story_logic", {})
        return success_response(
            data={
                "screenplay_id": screenplay.id,
                "title": screenplay.title,
                "story_health_score": story_logic.get("story_health_score"),
                "issues": story_logic.get("issues", []),
                "strengths": story_logic.get("strengths", []),
                "next_priority": story_logic.get("next_priority"),
                "ai_metadata": ai_meta,
            },
            message="Story health retrieved from AI analysis.",
        )


class CharacterViewSet(viewsets.ModelViewSet):
    """
    CRUD ViewSet for Character model.
    Scoped to screenplays the user has access to.
    """

    serializer_class = CharacterSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "backstory", "motivation", "voice_description"]
    ordering_fields = ["name", "role_type", "scene_count", "created_at"]
    ordering = ["name"]

    def get_queryset(self):
        user = self.request.user
        qs = Character.objects.filter(
            Q(screenplay__owner=user) | Q(screenplay__collaborators=user)
        ).distinct().select_related("screenplay")

        # Filter by screenplay
        screenplay_id = self.request.query_params.get("screenplay_id")
        if screenplay_id:
            qs = qs.filter(screenplay_id=screenplay_id)

        # Filter by role type
        role_type = self.request.query_params.get("role_type")
        if role_type:
            qs = qs.filter(role_type=role_type)

        return qs

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Character creation failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        character = serializer.save()
        return success_response(
            data=self.get_serializer(character).data,
            message=f'Character "{character.name}" created successfully.',
            status_code=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(
            data=serializer.data,
            message="Character retrieved successfully.",
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Character update failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        character = serializer.save()
        return success_response(
            data=self.get_serializer(character).data,
            message="Character updated successfully.",
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        name = instance.name
        instance.delete()
        return success_response(
            data=None,
            message=f'Character "{name}" deleted successfully.',
        )

    @action(detail=True, methods=["post"], url_path="voice-check")
    def voice_check(self, request, pk=None):
        """
        POST: Trigger AI character voice analysis for a specific scene.
        Requires: scene_content (str) in request body.
        """
        character = self.get_object()
        scene_content = request.data.get("scene_content", "")

        if not scene_content:
            return error_response(
                message="scene_content is required for voice check.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        try:
            from ai.domain_assistant import DomainAssistant
            assistant = DomainAssistant()
            result = assistant.check_character_voice(request.user, character, scene_content)
            return success_response(
                data=result,
                message=f'Voice check complete for {character.name}.',
                meta={"character_id": character.id},
            )
        except Exception as e:
            logger.error(f"Voice check failed: {e}")
            return error_response(
                message="Voice check failed. Please try again.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=["get"], url_path="arc")
    def arc(self, request, pk=None):
        """GET: All scenes featuring this character in chronological order."""
        character = self.get_object()
        scenes = Scene.objects.filter(
            characters_in_scene=character
        ).order_by("act", "scene_number").select_related("author")

        serializer = SceneListSerializer(scenes, many=True)
        return success_response(
            data=serializer.data,
            message=f"Character arc for {character.name} retrieved.",
            meta={
                "character": character.name,
                "scene_count": scenes.count(),
            },
        )


class SceneViewSet(viewsets.ModelViewSet):
    """
    CRUD ViewSet for Scene model.
    Supports collaborative locking and versioning.
    """

    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["heading", "synopsis", "content"]
    ordering_fields = ["scene_number", "act", "created_at", "updated_at"]
    ordering = ["act", "scene_number"]

    def get_queryset(self):
        user = self.request.user
        qs = Scene.objects.filter(
            Q(screenplay__owner=user) | Q(screenplay__collaborators=user)
        ).distinct().select_related("screenplay", "author", "locked_by")

        screenplay_id = self.request.query_params.get("screenplay_id")
        if screenplay_id:
            qs = qs.filter(screenplay_id=screenplay_id)

        act = self.request.query_params.get("act")
        if act:
            qs = qs.filter(act=act)

        scene_status = self.request.query_params.get("status")
        if scene_status:
            qs = qs.filter(status=scene_status)

        scene_type = self.request.query_params.get("scene_type")
        if scene_type:
            qs = qs.filter(scene_type=scene_type)

        return qs

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return SceneCreateSerializer
        if self.action == "retrieve":
            return SceneDetailSerializer
        return SceneListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data,
            context={"request": request},
        )
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Scene creation failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        scene = serializer.save(author=request.user)
        return success_response(
            data=SceneDetailSerializer(scene).data,
            message=f'Scene "{scene.heading}" created successfully.',
            status_code=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = SceneDetailSerializer(instance)
        return success_response(
            data=serializer.data,
            message="Scene retrieved successfully.",
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()

        # Check for collaborative lock
        if instance.locked_by and instance.locked_by != request.user:
            return error_response(
                message=f"Scene is locked by {instance.locked_by.email}.",
                status_code=status.HTTP_423_LOCKED,
            )

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial,
            context={"request": request},
        )
        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Scene update failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        scene = serializer.save()
        return success_response(
            data=SceneDetailSerializer(scene).data,
            message="Scene updated successfully.",
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        heading = instance.heading
        instance.delete()
        return success_response(data=None, message=f'Scene "{heading}" deleted.')

    @action(detail=True, methods=["get"], url_path="versions")
    def versions(self, request, pk=None):
        """GET all versions of a scene."""
        scene = self.get_object()
        versions = scene.versions.select_related("author").order_by("-version_number")
        serializer = SceneVersionSerializer(versions, many=True)
        return success_response(
            data=serializer.data,
            message="Scene versions retrieved.",
            meta={"count": versions.count(), "current_version": scene.version_number},
        )

    @action(detail=True, methods=["post"], url_path="promote-version")
    def promote_version(self, request, pk=None):
        """POST: Promote a specific version to canonical."""
        scene = self.get_object()
        version_id = request.data.get("version_id")

        if not version_id:
            return error_response(message="version_id is required.")

        try:
            version = SceneVersion.objects.get(id=version_id, scene=scene)
        except SceneVersion.DoesNotExist:
            return error_response(message="Version not found.", status_code=404)

        # Clear existing canonical flag
        SceneVersion.objects.filter(scene=scene, is_canonical=True).update(is_canonical=False)
        version.is_canonical = True
        version.save(update_fields=["is_canonical"])

        # Apply version content to scene
        scene.content = version.content
        scene.version_number = version.version_number
        scene.save(update_fields=["content", "version_number"])

        return success_response(
            data=SceneVersionSerializer(version).data,
            message=f"Version {version.version_number} promoted to canonical.",
        )

    @action(detail=True, methods=["post"], url_path="lock")
    def lock(self, request, pk=None):
        """POST: Lock a scene for exclusive editing."""
        scene = self.get_object()

        if scene.locked_by and scene.locked_by != request.user:
            return error_response(
                message=f"Scene is already locked by {scene.locked_by.email}.",
                status_code=status.HTTP_423_LOCKED,
            )

        scene.locked_by = request.user
        scene.save(update_fields=["locked_by"])
        return success_response(
            data={"locked_by": request.user.email, "scene_id": scene.id},
            message="Scene locked for editing.",
        )

    @action(detail=True, methods=["post"], url_path="unlock")
    def unlock(self, request, pk=None):
        """POST: Release the lock on a scene."""
        scene = self.get_object()

        if not scene.locked_by:
            return success_response(data=None, message="Scene is not locked.")

        if scene.locked_by != request.user and not request.user.is_staff:
            return error_response(
                message="You can only unlock scenes you have locked.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        scene.locked_by = None
        scene.save(update_fields=["locked_by"])
        return success_response(data=None, message="Scene unlocked.")

    @action(detail=True, methods=["get", "post"], url_path="notes")
    def notes(self, request, pk=None):
        """GET: list notes. POST: add a note."""
        scene = self.get_object()

        if request.method == "GET":
            note_type = request.query_params.get("note_type")
            resolved = request.query_params.get("resolved")
            notes = scene.notes.select_related("author").all()
            if note_type:
                notes = notes.filter(note_type=note_type)
            if resolved is not None:
                notes = notes.filter(resolved=resolved.lower() == "true")
            serializer = SceneNoteSerializer(notes, many=True)
            return success_response(
                data=serializer.data,
                message="Notes retrieved.",
                meta={"count": notes.count()},
            )

        serializer = SceneNoteSerializer(data={**request.data, "scene": scene.id})
        if not serializer.is_valid():
            return error_response(errors=serializer.errors, message="Note creation failed.")

        note = serializer.save(author=request.user, scene=scene)
        return success_response(
            data=SceneNoteSerializer(note).data,
            message="Note added successfully.",
            status_code=status.HTTP_201_CREATED,
        )


class SceneNoteViewSet(viewsets.ModelViewSet):
    """CRUD for standalone scene notes."""

    serializer_class = SceneNoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return SceneNote.objects.filter(
            Q(scene__screenplay__owner=user) | Q(scene__screenplay__collaborators=user)
        ).distinct().select_related("author", "scene")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return error_response(errors=serializer.errors, message="Note creation failed.")
        note = serializer.save(author=request.user)
        return success_response(
            data=self.get_serializer(note).data,
            message="Note created.",
            status_code=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response(errors=serializer.errors, message="Note update failed.")
        note = serializer.save()
        return success_response(data=self.get_serializer(note).data, message="Note updated.")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return success_response(data=None, message="Note deleted.")


class CollaboratorRoleViewSet(viewsets.GenericViewSet):
    """
    Manage collaborator roles on screenplays.
    list/create: via screenplay collaborators action.
    destroy: remove a collaborator from a screenplay.
    """

    serializer_class = CollaboratorRoleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return CollaboratorRole.objects.filter(
            Q(screenplay__owner=user) | Q(screenplay__collaborators=user)
        ).distinct().select_related("user", "screenplay")

    def destroy(self, request, *args, **kwargs):
        try:
            role = self.get_queryset().get(pk=kwargs.get("pk"))
        except CollaboratorRole.DoesNotExist:
            return error_response(message="Collaborator role not found.", status_code=404)

        if role.screenplay.owner != request.user:
            return error_response(
                message="Only the screenplay owner can remove collaborators.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        email = role.user.email
        role.delete()
        return success_response(data=None, message=f"Collaborator {email} removed.")
