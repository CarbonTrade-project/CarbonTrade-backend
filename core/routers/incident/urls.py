from django.urls import path

from .views import (
    DetectionListAPIView,
    ErrorDetailAPIView,
    ErrorListAPIView,
    HandlingListAPIView,
)

urlpatterns = [
    path("factories/<str:factory_id>/sensors/<str:sensor_id>/anomalies",
        ErrorListAPIView.as_view(),
        name="factory-sensor-anomaly-list",),
    path("factories/<str:factory_id>/sensors/<str:sensor_id>/anomalies/<str:pk>",
        ErrorDetailAPIView.as_view(),
        name="factory-sensor-anomaly-detail",),
    # 原本的 detection / handling 維持不變
    path("detection/", DetectionListAPIView.as_view(), name="detection-list"),
    path("handling/", HandlingListAPIView.as_view(), name="handling-list"),
]
