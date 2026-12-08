from django.urls import path

from .views import (
    LogListAPIView,
    SensorDataListAPIView,
    SensorDetailAPIView,
    SensorListAPIView,
)

urlpatterns = [
    path("sensors/", SensorListAPIView.as_view(), name="sensor-list"),
    path("sensors/<str:pk>/", SensorDetailAPIView.as_view(), name="sensor-detail"),
    # path("sensor_datas/", SensorDataListAPIView.as_view(), name="sensor-data-list"),
    # path("logs/", LogListAPIView.as_view(), name="log-list"),
]
