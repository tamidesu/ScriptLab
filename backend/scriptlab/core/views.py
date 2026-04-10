"""
ScriptLab Core Views
=====================
Authentication, registration, user profile, and onboarding endpoints.
"""

import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserMeSerializer,
)

logger = logging.getLogger(__name__)


def success_response(data=None, message="Success", meta=None, status_code=200):
    """Standardized success response wrapper."""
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
    """Standardized error response wrapper."""
    return Response(
        {
            "success": False,
            "data": None,
            "message": message,
            "errors": errors or {},
        },
        status=status_code,
    )


class RegisterView(APIView):
    """
    POST /api/auth/register/
    Register a new ScriptLab user.
    Returns user data + JWT tokens on success.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Registration failed. Please check your input.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        user = serializer.save()

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        # Return full profile
        profile_serializer = UserMeSerializer(user)

        return success_response(
            data={
                "user": profile_serializer.data,
                "tokens": {
                    "access": access_token,
                    "refresh": refresh_token,
                },
            },
            message="Account created successfully. Welcome to ScriptLab!",
            status_code=status.HTTP_201_CREATED,
        )


class MeView(APIView):
    """
    GET  /api/auth/me/ — Get current user's full profile
    PATCH /api/auth/me/ — Update profile fields
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserMeSerializer(request.user)
        return success_response(
            data=serializer.data,
            message="Profile retrieved successfully.",
        )

    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )

        if not serializer.is_valid():
            return error_response(
                errors=serializer.errors,
                message="Profile update failed. Please check your input.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()

        # Return full profile after update
        full_serializer = UserMeSerializer(request.user)
        return success_response(
            data=full_serializer.data,
            message="Profile updated successfully.",
        )


class OnboardingCompleteView(APIView):
    """
    POST /api/auth/onboarding-complete/
    Marks the user as having completed the onboarding flow.
    Expects optional: first_name, last_name, bio, role (if changing during onboarding).
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        if user.onboarded:
            return success_response(
                data=UserMeSerializer(user).data,
                message="Onboarding already completed.",
            )

        # Apply any profile data submitted during onboarding
        updatable_fields = ["first_name", "last_name", "bio", "role"]
        for field in updatable_fields:
            if field in request.data:
                setattr(user, field, request.data[field])

        user.onboarded = True
        user.save(update_fields=["first_name", "last_name", "bio", "role", "onboarded"])

        serializer = UserMeSerializer(user)
        return success_response(
            data=serializer.data,
            message="Onboarding complete! Your workspace is ready.",
        )


class ChangePasswordView(APIView):
    """
    POST /api/auth/change-password/
    Change the authenticated user's password.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        current_password = request.data.get("current_password", "")
        new_password = request.data.get("new_password", "")
        new_password_confirm = request.data.get("new_password_confirm", "")

        if not user.check_password(current_password):
            return error_response(
                errors={"current_password": "Incorrect current password."},
                message="Password change failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        if new_password != new_password_confirm:
            return error_response(
                errors={"new_password_confirm": "New passwords do not match."},
                message="Password change failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        if len(new_password) < 8:
            return error_response(
                errors={"new_password": "Password must be at least 8 characters."},
                message="Password change failed.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save(update_fields=["password"])

        # Invalidate current tokens by issuing new ones
        refresh = RefreshToken.for_user(user)
        return success_response(
            data={
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                }
            },
            message="Password changed successfully. New tokens issued.",
        )
