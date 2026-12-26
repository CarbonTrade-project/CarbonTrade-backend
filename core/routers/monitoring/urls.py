from django.urls import path

from .views import (
    FactorySensorDetailAPIView,
    FactorySensorListAPIView,
    LogListAPIView,
    LogDetailAPIView,
    SensorDataListAPIView,
)

urlpatterns = [
    path("factories/<str:factory_id>/sensors",
        FactorySensorListAPIView.as_view(),
        name="factory-sensor-list",),
    path("factories/<str:factory_id>/sensors/<str:sensor_id>",
        FactorySensorDetailAPIView.as_view(),
        name="factory-sensor-detail",),
    path("factories/<str:factory_id>/sensors/<str:sensor_id>/logs",
        LogListAPIView.as_view(),
        name="factory-sensor-log-list",),
    path("factories/<str:factory_id>/sensors/<str:sensor_id>/logs/<str:log_id>",
        LogDetailAPIView.as_view(),
        name="factory-sensor-log-detail",),
    path(
        "factories/<str:factory_id>/sensors/<str:sensor_id>/data",
        SensorDataListAPIView.as_view(),
    ),
]
