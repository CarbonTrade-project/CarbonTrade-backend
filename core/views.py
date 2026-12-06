from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .containers import Container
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

PAGINATION_PARAMS = [
    OpenApiParameter(name="page", type=int, default=1, description="頁碼"),
    OpenApiParameter(name="limit", type=int, default=50, description="每頁筆數"),
]


def paginate_queryset(queryset, query_params):
    try:
        page = max(int(query_params.get("page", 1)), 1)
        limit = max(int(query_params.get("limit", 50)), 1)
    except ValueError:
        page, limit = 1, 50
    start = (page - 1) * limit
    return queryset[start : start + limit]


class FactoryListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS
        + [
            OpenApiParameter(name="factory_index", type=str, description="工廠編號"),
            OpenApiParameter(name="name", type=str, description="工廠名稱"),
            OpenApiParameter(name="purpose", type=str, description="用途"),
        ],
        responses=FactorySerializer(many=True),
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Factory.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        serializer = FactorySerializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def post(self, request):
        serializer = FactorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class FactoryDetailAPIView(APIView):
    @extend_schema(responses=FactorySerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance)
        return Response(serializer.data)

    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def patch(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SensorListAPIView(APIView):
    @extend_schema(parameters=PAGINATION_PARAMS, responses=SensorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Sensor.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        serializer = SensorSerializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(request=SensorSerializer, responses=SensorSerializer)
    def post(self, request):
        serializer = SensorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SensorDetailAPIView(APIView):
    @extend_schema(responses=SensorSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Sensor, pk=pk)
        return Response(SensorSerializer(instance).data)

    @extend_schema(request=SensorSerializer, responses=SensorSerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Sensor, pk=pk)
        serializer = SensorSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        get_object_or_404(Sensor, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class EmployeeListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=EmployeeSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Employee.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(EmployeeSerializer(queryset, many=True).data)

    @extend_schema(request=EmployeeSerializer, responses=EmployeeSerializer)
    def post(self, request):
        serializer = EmployeeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class EmployeeDetailAPIView(APIView):
    @extend_schema(responses=EmployeeSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Employee, pk=pk)
        return Response(EmployeeSerializer(instance).data)

    @extend_schema(request=EmployeeSerializer, responses=EmployeeSerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Employee, pk=pk)
        serializer = EmployeeSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        get_object_or_404(Employee, pk=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SensorDataListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=SensorDataSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            SensorData.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(SensorDataSerializer(queryset, many=True).data)


class LogListAPIView(APIView):
    @extend_schema(parameters=PAGINATION_PARAMS, responses=LogSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(Log.objects.all(), request.query_params)
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(LogSerializer(queryset, many=True).data)


class ErrorListAPIView(APIView):
    @extend_schema(parameters=PAGINATION_PARAMS, responses=ErrorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Error.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(ErrorSerializer(queryset, many=True).data)

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def post(self, request):
        serializer = ErrorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ErrorDetailAPIView(APIView):
    @extend_schema(responses=ErrorSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Error, pk=pk)
        return Response(ErrorSerializer(instance).data)

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def patch(self, request, pk):
        instance = get_object_or_404(Error, pk=pk)
        serializer = ErrorSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class DetectionListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=DetectionSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Detection.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(DetectionSerializer(queryset, many=True).data)

    @extend_schema(request=DetectionSerializer, responses=DetectionSerializer)
    def post(self, request):
        serializer = DetectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class HandlingListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=HandlingSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Handling.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(HandlingSerializer(queryset, many=True).data)

    @extend_schema(request=HandlingSerializer, responses=HandlingSerializer)
    def post(self, request):
        serializer = HandlingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ExchangeListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS, responses=ExchangeSerializer(many=True)
    )
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(
            Exchange.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(ExchangeSerializer(queryset, many=True).data)

    @extend_schema(request=ExchangeSerializer, responses=ExchangeSerializer)
    def post(self, request):
        serializer = ExchangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CarbonTradingRecordListAPIView(APIView):
    @extend_schema(
        parameters=PAGINATION_PARAMS,
        responses=CarbonTradingRecordSerializer(many=True),
    )
    @inject
    def get(
        self,
        request,
        controller: CarbonTradeController = Provide[Container.carbon_trade_controller],
    ):
        queryset = controller.filter_queryset(
            CarbonTradingRecord.objects.all(), request.query_params
        )
        queryset = paginate_queryset(queryset, request.query_params)
        return Response(CarbonTradingRecordSerializer(queryset, many=True).data)

    @extend_schema(
        request=CarbonTradingRecordSerializer,
        responses=CarbonTradingRecordSerializer,
    )
    @inject
    def post(
        self,
        request,
        controller: CarbonTradeController = Provide[Container.carbon_trade_controller],
    ):
        serializer = CarbonTradingRecordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        controller.execute_trade(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CarbonTradingRecordDetailAPIView(APIView):
    @extend_schema(responses=CarbonTradingRecordSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(CarbonTradingRecord, pk=pk)
        return Response(CarbonTradingRecordSerializer(instance).data)

    @extend_schema(
        request=CarbonTradingRecordSerializer,
        responses=CarbonTradingRecordSerializer,
    )
    def patch(self, request, pk):
        instance = get_object_or_404(CarbonTradingRecord, pk=pk)
        serializer = CarbonTradingRecordSerializer(
            instance, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
