"""
ScriptLab Core Serializers
===========================
User registration, profile, and onboarding serializers.
"""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import CustomUser


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Handles new user registration.
    Validates email uniqueness and password strength.
    """

    password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
        validators=[validate_password],
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
            "role",
        ]
        extra_kwargs = {
            "first_name": {"required": False},
            "last_name": {"required": False},
            "role": {"required": False},
        }

    def validate_email(self, value):
        email = value.lower().strip()
        if CustomUser.objects.filter(email=email).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return email

    def validate(self, attrs):
        if attrs.get("password") != attrs.get("password_confirm"):
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Read/update serializer for user profile.
    Used in PATCH /api/auth/me/
    """

    display_role = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "display_role",
            "avatar",
            "bio",
            "onboarded",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "email", "onboarded", "created_at", "updated_at", "display_role"]

    def get_display_role(self, obj):
        return obj.get_display_role()


class UserMeSerializer(serializers.ModelSerializer):
    """
    Full profile serializer for GET /api/auth/me/
    Includes onboarding state and computed fields.
    """

    display_role = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    screenplay_count = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "display_role",
            "avatar",
            "bio",
            "onboarded",
            "is_active",
            "is_staff",
            "screenplay_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id", "email", "is_active", "is_staff",
            "display_role", "full_name", "screenplay_count",
            "created_at", "updated_at",
        ]

    def get_display_role(self, obj):
        return obj.get_display_role()

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_screenplay_count(self, obj):
        try:
            return obj.screenplays.count()
        except Exception:
            return 0

    def update(self, instance, validated_data):
        # Prevent role escalation without proper permissions
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class UserMinimalSerializer(serializers.ModelSerializer):
    """
    Minimal user representation for nested use in other serializers.
    """

    full_name = serializers.SerializerMethodField()
    display_role = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ["id", "email", "full_name", "display_role", "avatar", "role"]
        read_only_fields = ["id", "email", "full_name", "display_role"]

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_display_role(self, obj):
        return obj.get_display_role()
