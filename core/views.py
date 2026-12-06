from rest_framework import viewsets
from .controllers import BaseTableController, CarbonTradeController
from .models import (
    CarbonTradingRecord,
    Detection,
    Employee,
    Error,
    Exchange,
    Factory,
    Handling,
    Log,
    Sensor,
    SensorData,
)
from .serializers import (
    CarbonTradingRecordSerializer,
    DetectionSerializer,
    EmployeeSerializer,
    ErrorSerializer,
    ExchangeSerializer,
    FactorySerializer,
    HandlingSerializer,
    LogSerializer,
    SensorDataSerializer,
    SensorSerializer,
)


class BaseControllerViewSet(viewsets.ModelViewSet):
    """共用的 ViewSet 基底類別，自動將查詢請求導向 Controller 過濾"""
    controller_class = BaseTableController
    def get_queryset(self):
        queryset = super().get_queryset()
        return self.controller_class.filter_queryset(
            queryset, self.request.query_params
        )


class FactoryViewSet(BaseControllerViewSet):
    queryset = Factory.objects.all()
    serializer_class = FactorySerializer


class SensorViewSet(BaseControllerViewSet):
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer


class EmployeeViewSet(BaseControllerViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class SensorDataViewSet(BaseControllerViewSet):
    # 限制預設只取前 500 筆，避免 10,080 筆資料一次回傳造成前端卡頓
    queryset = SensorData.objects.all()[:500]
    serializer_class = SensorDataSerializer


class LogViewSet(BaseControllerViewSet):
    queryset = Log.objects.all()[:500]
    serializer_class = LogSerializer


class ErrorViewSet(BaseControllerViewSet):
    queryset = Error.objects.all()
    serializer_class = ErrorSerializer


class DetectionViewSet(BaseControllerViewSet):
    queryset = Detection.objects.all()
    serializer_class = DetectionSerializer


class HandlingViewSet(BaseControllerViewSet):
    queryset = Handling.objects.all()
    serializer_class = HandlingSerializer


class ExchangeViewSet(BaseControllerViewSet):
    queryset = Exchange.objects.all()
    serializer_class = ExchangeSerializer


class CarbonTradingRecordViewSet(BaseControllerViewSet):
    queryset = CarbonTradingRecord.objects.all()
    serializer_class = CarbonTradingRecordSerializer
    controller_class = CarbonTradeController

    # 覆寫新增動作，交由 CarbonTradeController 執行交易邏輯
    def perform_create(self, serializer):
        self.controller_class.execute_trade(serializer)