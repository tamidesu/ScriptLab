"""
ScriptLab Core Models
======================
Custom user model with role-based access for screenplay collaboration.
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class CustomUserManager(BaseUserManager):
    """
    Custom user manager for email-based authentication.
    Removes username requirement.
    """

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    """
    Custom user model for ScriptLab.
    Uses email as the primary identifier (USERNAME_FIELD).
    Includes role-based access control for screenplay collaboration.
    """

    ROLE_CHOICES = [
        ("screenwriter", "Screenwriter"),
        ("co_author", "Co-Author"),
        ("editor", "Editor"),
        ("producer", "Producer"),
    ]

    # Override username to be optional
    username = models.CharField(max_length=150, blank=True, unique=False)
    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="screenwriter",
        help_text="User's primary role on the platform",
    )
    avatar = models.ImageField(
        upload_to="avatars/",
        null=True,
        blank=True,
        help_text="Profile avatar image",
    )
    bio = models.TextField(
        blank=True,
        help_text="Short biography or writing background",
    )
    onboarded = models.BooleanField(
        default=False,
        help_text="Whether the user has completed the onboarding flow",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-created_at"]

    def __str__(self):
        return self.email

    def get_display_role(self) -> str:
        """Returns a human-readable role label."""
        return dict(self.ROLE_CHOICES).get(self.role, "Unknown")

    def get_full_name(self) -> str:
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name if full_name else self.email
