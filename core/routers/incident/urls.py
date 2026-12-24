from django.urls import path

from .views import (
    ErrorDetailAPIView,
    ErrorListAPIView,
    DetectionListAPIView,
    FactoryErrorListAPIView,
)

urlpatterns = [
    path("factories/<str:factory_id>/sensors/anomalies",
        FactoryErrorListAPIView.as_view(),
        name="factory-sensor-anomaly-list",),
    path("factories/<str:factory_id>/sensors/<str:sensor_id>/anomalies",
        ErrorListAPIView.as_view(),
        name="factory-sensor-anomaly-list",),
    path("factories/<str:factory_id>/sensors/<str:sensor_id>/anomalies/<str:pk>",
        ErrorDetailAPIView.as_view(),
        name="factory-sensor-anomaly-detail",),
    path("detection/", DetectionListAPIView.as_view(), name="detection-list"),
]
