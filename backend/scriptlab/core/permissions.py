"""
ScriptLab Core Permissions
===========================
Custom DRF permission classes for role-based access control.
"""

from rest_framework.permissions import BasePermission, IsAuthenticated


class IsScreenwriter(BasePermission):
    """
    Allows access only to users with the 'screenwriter' role.
    Screenwriters have full create/edit rights on their own content.
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "screenwriter"
        )


class IsEditor(BasePermission):
    """
    Allows access to users with 'editor' or 'screenwriter' roles.
    Editors can read and annotate content but cannot create primary entities.
    Screenwriters are also granted editor-level access.
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ["editor", "screenwriter"]
        )


class IsProducer(BasePermission):
    """
    Allows read-only access to users with the 'producer' role.
    Producers can view progress and story health but cannot edit screenplay content.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role == "producer":
            return request.method in ["GET", "HEAD", "OPTIONS"]
        return False


class IsCollaborator(BasePermission):
    """
    Allows any authenticated user who has access to a given screenplay.
    Checks for ownership or collaborator relationship.
    Used as a base permission — object-level checks enforce screenplay access.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        user = request.user

        # Direct ownership
        if hasattr(obj, "owner") and obj.owner == user:
            return True

        # Screenplay collaborator
        if hasattr(obj, "collaborators"):
            return obj.collaborators.filter(pk=user.pk).exists()

        # Nested objects (Scene, Character belong to a Screenplay)
        screenplay = getattr(obj, "screenplay", None)
        if screenplay:
            if screenplay.owner == user:
                return True
            return screenplay.collaborators.filter(pk=user.pk).exists()

        return False


class IsOwnerOrCollaborator(BasePermission):
    """
    Allows full access to screenplay owners.
    Allows read-only access to collaborators by default.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        user = request.user

        # Get the screenplay context
        screenplay = None
        if hasattr(obj, "owner"):
            # obj is a Screenplay
            if obj.owner == user:
                return True
            screenplay = obj
        elif hasattr(obj, "screenplay"):
            screenplay = obj.screenplay
            if screenplay.owner == user:
                return True

        if screenplay:
            collaborator_qs = screenplay.collaborators.filter(pk=user.pk)
            if collaborator_qs.exists():
                # Collaborators can read; full edit depends on role
                if request.method in ["GET", "HEAD", "OPTIONS"]:
                    return True
                # Editors and co-authors can modify
                from screenplay.models import CollaboratorRole
                collab_role = CollaboratorRole.objects.filter(
                    screenplay=screenplay, user=user
                ).first()
                if collab_role and collab_role.role in ["co_author", "editor"]:
                    return True

        return False
