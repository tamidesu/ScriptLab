"""
ScriptLab Core URL Configuration
==================================
Authentication and user management endpoints.
"""

from django.urls import path
from .views import (
    RegisterView,
    MeView,
    OnboardingCompleteView,
    ChangePasswordView,
)

urlpatterns = [
    # Registration
    path("register/", RegisterView.as_view(), name="auth-register"),

    # Current user profile
    path("me/", MeView.as_view(), name="auth-me"),

    # Onboarding
    path("onboarding-complete/", OnboardingCompleteView.as_view(), name="auth-onboarding-complete"),

    # Password management
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
]
