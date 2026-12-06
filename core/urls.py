from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    CarbonTradingRecordViewSet,
    DetectionViewSet,
    EmployeeViewSet,
    ErrorViewSet,
    ExchangeViewSet,
    FactoryViewSet,
    HandlingViewSet,
    LogViewSet,
    SensorDataViewSet,
    SensorViewSet,
)

router = DefaultRouter()

# 將全部 10 個 ViewSet 統一註冊（注射）進 Router
router.register(r"factorys", FactoryViewSet, basename="factorys")
router.register(r"sensors", SensorViewSet, basename="sensors")
router.register(r"employees", EmployeeViewSet, basename="employees")
router.register(r"sensor_datas", SensorDataViewSet, basename="sensor_datas")
router.register(r"logs", LogViewSet, basename="logs")
router.register(r"errors", ErrorViewSet, basename="errors")
router.register(r"detection", DetectionViewSet, basename="detection")
router.register(r"handling", HandlingViewSet, basename="handling")
router.register(r"exchanges", ExchangeViewSet, basename="exchanges")
router.register(
    r"carbon_trading_records",
    CarbonTradingRecordViewSet,
    basename="carbon_trading_records",
)

urlpatterns = [
    path("", include(router.urls)),
]