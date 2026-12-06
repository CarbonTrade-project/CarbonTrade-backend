from rest_framework import status, viewsets
from rest_framework.response import Response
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
    controller_class = BaseTableController

    def get_queryset(self):
        queryset = super().get_queryset()
        return self.controller_class.filter_queryset(
            queryset, self.request.query_params
        )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return self.update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)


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

    def perform_create(self, serializer):
        self.controller_class.execute_trade(serializer)