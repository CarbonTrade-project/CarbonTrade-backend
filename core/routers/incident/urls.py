from django.urls import path

from .views import (
    DetectionListAPIView,
    ErrorDetailAPIView,
    ErrorListAPIView,
    HandlingListAPIView,
)

urlpatterns = [
    # path("errors/", ErrorListAPIView.as_view(), name="error-list"),
    # path("errors/<int:pk>/", ErrorDetailAPIView.as_view(), name="error-detail"),
    # path("detection/", DetectionListAPIView.as_view(), name="detection-list"),
    # path("handling/", HandlingListAPIView.as_view(), name="handling-list"),
]
