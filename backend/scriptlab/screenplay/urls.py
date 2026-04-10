"""
ScriptLab Screenplay URL Configuration
========================================
URL routing for all screenplay domain views.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ScreenplayViewSet,
    CharacterViewSet,
    SceneViewSet,
    SceneNoteViewSet,
    CollaboratorRoleViewSet,
)

router = DefaultRouter()
router.register(r"screenplays", ScreenplayViewSet, basename="screenplay")
router.register(r"characters", CharacterViewSet, basename="character")
router.register(r"scenes", SceneViewSet, basename="scene")
router.register(r"notes", SceneNoteViewSet, basename="scene-note")
router.register(r"collaborator-roles", CollaboratorRoleViewSet, basename="collaborator-role")

urlpatterns = [
    path("", include(router.urls)),
]
