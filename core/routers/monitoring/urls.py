from django.urls import path

from .views import (
    FactorySensorDetailAPIView,
    FactorySensorListAPIView,
    LogListAPIView,
    SensorDataListAPIView,
    SensorDetailAPIView,
    SensorListAPIView,
)

urlpatterns = [
    path("sensors/", SensorListAPIView.as_view(), name="sensor-list"),
    path("sensors/<str:pk>/", SensorDetailAPIView.as_view(), name="sensor-detail"),
    path("sensor_datas/", SensorDataListAPIView.as_view(), name="sensor-data-list"),
    path("logs/", LogListAPIView.as_view(), name="log-list"),
    path(
        "factories/<str:factory_id>/sensors",
        FactorySensorListAPIView.as_view(),
        name="factory-sensor-list",
    ),
    path(
        "factories/<str:factory_id>/sensors/<str:sensor_id>/logs/<str:log_id>",
        LogListAPIView.as_view(),
        name="factory-sensor-log-detail",
    ),
    path(
        "factories/<str:factory_id>/sensors/<str:sensor_id>/logs",
        LogListAPIView.as_view(),
        name="factory-sensor-log-list",
    ),
    path(
        "factories/<str:factory_id>/sensors/<str:sensor_id>",
        FactorySensorDetailAPIView.as_view(),
        name="factory-sensor-detail",
    ),
]
