"""
ScriptLab AI App Config
========================
Wires AI signals on app startup.
"""

from django.apps import AppConfig


class AiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ai"
    verbose_name = "AI Co-Author"

    def ready(self):
        import ai.signals  # noqa: F401 — registers signal handlers
