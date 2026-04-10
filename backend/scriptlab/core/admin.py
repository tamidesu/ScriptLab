"""
ScriptLab Core Admin
=====================
Jazzmin-enhanced Django admin for CustomUser management.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """
    Admin configuration for ScriptLab's custom user model.
    Enhanced with Jazzmin styling and screenplay-relevant fields.
    """

    model = CustomUser
    list_display = [
        "email",
        "get_full_name",
        "role",
        "onboarded",
        "is_active",
        "is_staff",
        "created_at",
        "avatar_preview",
    ]
    list_filter = [
        "role",
        "onboarded",
        "is_active",
        "is_staff",
        "is_superuser",
        "created_at",
    ]
    search_fields = ["email", "first_name", "last_name", "bio"]
    ordering = ["-created_at"]
    list_per_page = 25

    fieldsets = (
        (
            "Account",
            {
                "fields": ("email", "password"),
                "classes": ("wide",),
            },
        ),
        (
            "Personal Information",
            {
                "fields": ("first_name", "last_name", "avatar", "bio"),
                "classes": ("wide",),
            },
        ),
        (
            "ScriptLab Profile",
            {
                "fields": ("role", "onboarded"),
                "classes": ("wide",),
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Important Dates",
            {
                "fields": ("last_login", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "first_name",
                    "last_name",
                    "role",
                    "password1",
                    "password2",
                ),
            },
        ),
    )

    readonly_fields = ["created_at", "updated_at", "last_login"]

    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = "Full Name"

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html(
                '<img src="{}" width="32" height="32" style="border-radius:50%;" />',
                obj.avatar.url,
            )
        return format_html('<span style="color: #888;">No avatar</span>')
    avatar_preview.short_description = "Avatar"
    avatar_preview.allow_tags = True
