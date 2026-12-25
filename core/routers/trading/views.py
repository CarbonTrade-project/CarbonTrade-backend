from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.exceptions import ApiResponse
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import CarbonTradingRecord, Exchange

from .controllers import CarbonTradeController
from .serializers import CarbonTradingRecordSerializer, ExchangeSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated

@extend_schema(tags=["Exchanges"])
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
        return ApiResponse.ok({"items": ExchangeSerializer(queryset, many=True).data})

    @extend_schema(request=ExchangeSerializer, responses=ExchangeSerializer)
    def post(self, request):
        serializer = ExchangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return ApiResponse.created(serializer.data)

@extend_schema(tags=["Exchanges"])
class ExchangeDetailAPIView(APIView):
    def get_permissions(self):
            if self.request.method == "GET":
                return [AllowAny()]
            return [IsAuthenticated()]
    
    @extend_schema(responses=ExchangeSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Exchange, pk=pk)
        return ApiResponse.ok(ExchangeSerializer(instance).data)

@extend_schema(tags=["CarbonTradingRecord"])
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
        return ApiResponse.ok({"items": CarbonTradingRecordSerializer(queryset, many=True).data})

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
        controller.execute_trade(serializer, request.user)
        return ApiResponse.created(serializer.data)

@extend_schema(tags=["CarbonTradingRecord"])
class CarbonTradingRecordDetailAPIView(APIView):
    @extend_schema(responses=CarbonTradingRecordSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(CarbonTradingRecord, pk=pk)
        return ApiResponse.ok(CarbonTradingRecordSerializer(instance).data)

    @extend_schema(
        request=CarbonTradingRecordSerializer,
        responses=CarbonTradingRecordSerializer,
    )
    @inject
    def patch(
        self,
        request,
        pk,
        controller: CarbonTradeController = Provide[Container.carbon_trade_controller],
    ):
        instance = get_object_or_404(CarbonTradingRecord, pk=pk)
        serializer = CarbonTradingRecordSerializer(
            instance, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        controller.update_trade(serializer, request.user)
        return ApiResponse.ok(serializer.data)