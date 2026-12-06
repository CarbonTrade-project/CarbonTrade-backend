from django.urls import path

from .views import (
    CarbonTradingRecordDetailAPIView,
    CarbonTradingRecordListAPIView,
    DetectionListAPIView,
    EmployeeDetailAPIView,
    EmployeeListAPIView,
    ErrorDetailAPIView,
    ErrorListAPIView,
    ExchangeListAPIView,
    FactoryDetailAPIView,
    FactoryListAPIView,
    HandlingListAPIView,
    LogListAPIView,
    SensorDataListAPIView,
    SensorDetailAPIView,
    SensorListAPIView,
)

urlpatterns = [
    path("factorys/", FactoryListAPIView.as_view(), name="factory-list"),
    path("factorys/<int:pk>/", FactoryDetailAPIView.as_view(), name="factory-detail"),
    path("sensors/", SensorListAPIView.as_view(), name="sensor-list"),
    path("sensors/<int:pk>/", SensorDetailAPIView.as_view(), name="sensor-detail"),
    path("employees/", EmployeeListAPIView.as_view(), name="employee-list"),
    path(
        "employees/<int:pk>/", EmployeeDetailAPIView.as_view(), name="employee-detail"
    ),
    path("sensor_datas/", SensorDataListAPIView.as_view(), name="sensor-data-list"),
    path("logs/", LogListAPIView.as_view(), name="log-list"),
    path("errors/", ErrorListAPIView.as_view(), name="error-list"),
    path("errors/<int:pk>/", ErrorDetailAPIView.as_view(), name="error-detail"),
    path("detection/", DetectionListAPIView.as_view(), name="detection-list"),
    path("handling/", HandlingListAPIView.as_view(), name="handling-list"),
    path("exchanges/", ExchangeListAPIView.as_view(), name="exchange-list"),
    path(
        "carbon_trading_records/",
        CarbonTradingRecordListAPIView.as_view(),
        name="carbon-trading-record-list",
    ),
    path(
        "carbon_trading_records/<int:pk>/",
        CarbonTradingRecordDetailAPIView.as_view(),
        name="carbon-trading-record-detail",
    ),
]
