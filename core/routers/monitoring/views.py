from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import connection
from drf_spectacular.utils import extend_schema, OpenApiExample
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.exceptions import ApiResponse
from core.common.permissions import HasValidFactoryApiKey, IsFactoryOwnerOrReadOnly
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.common.search import SEARCH_PARAM, search_queryset
from core.containers import Container
from core.models import Factory, FactoryApiKey, Log, Sensor, SensorData

from .serializers import (
    FactorySensorSerializer,
    LogSerializer,
    SensorDataSerializer,
    SensorSerializer,
)

@extend_schema(tags=["Logs"])
class LogListAPIView(APIView):
    def get_authenticators(self):
        # POST 時關閉 JWT 驗證（只用 X-API-Key）
        if self.request and self.request.method == "POST":
            return []
        return super().get_authenticators()

    def get_permissions(self):
        if self.request.method == "POST":
            return [HasValidFactoryApiKey()]
        return [IsAuthenticated(), IsFactoryOwnerOrReadOnly()]

    @extend_schema(parameters=PAGINATION_PARAMS, responses=LogSerializer(many=True))
    @inject
    def get(
        self,
        request,
        factory_id,
        sensor_id,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        base_qs = Log.objects.filter(sensor=sensor).order_by("-timestamp")
        queryset = controller.filter_queryset(base_qs, request.query_params)
        queryset = paginate_queryset(queryset, request.query_params)
        return ApiResponse.ok({"items": LogSerializer(queryset, many=True).data})

    # CREATE SEQUENCE IF NOT EXISTS log_seq START WITH 1369;
    # SELECT setval('log_seq', 1369, false);
    @extend_schema(
        request=LogSerializer,
        responses={201: LogSerializer},
        auth=[{"ApiKeyAuth": []}],
        examples=[
            OpenApiExample(
                name="預設日誌範例",
                summary="感測器日誌上傳",
                value={
                    "timestamp": "2026-11-02T02:00:00Z",
                    "text": "Historical Electricity Load (kW):2102.42,Voltage Level (V):222.01,Current Level (A):9.47,Power Factor:0.955",
                },
                request_only=True,
            ),
        ],
    )
    def post(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        serializer = LogSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 自動由 PostgreSQL Sequence 取得唯一編號，不會撞號
        new_id = request.data.get("log_id") or next_seq_index("log_seq", "L")
        serializer.save(log_index=new_id, sensor=sensor)
        return ApiResponse.created(serializer.data)


@extend_schema(tags=["Logs"])
class LogDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(request=LogSerializer, responses=LogSerializer)
    def patch(self, request, factory_id, sensor_id, log_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        log = get_object_or_404(Log, pk=log_id, sensor=sensor)
        serializer = LogSerializer(log, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return ApiResponse.ok(serializer.data)


# ===== 廠區頁面：某間工廠底下的感測器 =====

@extend_schema(tags=["Sensors"])
class FactorySensorListAPIView(APIView):
    """
    GET  /api/v1/factories/<factory_id>/sensors：列出這間工廠的全部感測器
    POST /api/v1/factories/<factory_id>/sensors：新增感測器（只限這間工廠的負責人）
    """

    # 設定 permission_classes 會蓋掉全域預設，所以要再寫一次 IsAuthenticated
    # IsAuthenticated：一定要登入；IsFactoryOwnerOrReadOnly：寫入時要是這間工廠的負責人
    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(parameters=[SEARCH_PARAM], responses=FactorySensorSerializer(many=True))
    def get(self, request, factory_id):
        # 工廠不存在 → 404；前端收到 404 會顯示成空清單
        factory = get_object_or_404(Factory, pk=factory_id)
        sensors = Sensor.objects.filter(factory=factory).order_by("sensor_index")
        # ?q=文字：只搜尋感測器編號
        sensors = search_queryset(sensors, request.query_params, ["sensor_index"])
        return ApiResponse.ok({"items": FactorySensorSerializer(sensors, many=True).data})

    @extend_schema(request=FactorySensorSerializer, responses={201: FactorySensorSerializer})
    def post(self, request, factory_id):
        factory = get_object_or_404(Factory, pk=factory_id)
        serializer = FactorySensorSerializer(data=request.data)
        # 驗證失敗（必填欄位空白、編號重複）→ 400
        serializer.is_valid(raise_exception=True)
        # 工廠由網址決定，不讓前端自己填
        serializer.save(factory=factory)
        return ApiResponse.created(serializer.data)

@extend_schema(tags=["Sensors"])
class FactorySensorDetailAPIView(APIView):
    """
    GET    /api/v1/factories/<factory_id>/sensors/<sensor_id>：查詢單一感測器
    PATCH  /api/v1/factories/<factory_id>/sensors/<sensor_id>：修改（只限負責人）
    DELETE /api/v1/factories/<factory_id>/sensors/<sensor_id>：刪除（只限負責人）
    """

    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(responses=FactorySensorSerializer)
    def get(self, request, factory_id, sensor_id):
        # 同時比對兩個條件：感測器不存在、或不屬於這間工廠，都回傳 404
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        return ApiResponse.ok(FactorySensorSerializer(sensor).data)

    @extend_schema(request=FactorySensorSerializer, responses=FactorySensorSerializer)
    def patch(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        # partial=True：只更新有傳來的欄位，沒傳的保持原樣
        serializer = FactorySensorSerializer(sensor, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return ApiResponse.ok(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        # 注意：models 設定 on_delete=CASCADE，這個感測器的量測資料、日誌也會一起刪除
        sensor.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# CREATE SEQUENCE IF NOT EXISTS sensor_data_seq START WITH 10081;
# SELECT setval('sensor_data_seq', 10081, false);
def next_seq_index(seq_name: str, prefix: str, width: int = 9) -> str:
    """透過 PostgreSQL Sequence 安全發號，多感測器併發絕對不重複"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT nextval(%s)", [seq_name])
        num = cursor.fetchone()[0]
    return f"{prefix}{num:0{width}d}"

@extend_schema(tags=["SensorData"])
class SensorDataListAPIView(APIView):
    def get_authenticators(self):
        # POST 時關閉 JWT 驗證（只用 X-API-Key）
        if self.request and self.request.method == "POST":
            return []
        return super().get_authenticators()

    def get_permissions(self):
        if self.request.method == "POST":
            return [HasValidFactoryApiKey()]
        return [IsAuthenticated(), IsFactoryOwnerOrReadOnly()]

    @extend_schema(parameters=PAGINATION_PARAMS, responses=SensorDataSerializer(many=True))
    @inject
    def get(
        self,
        request,
        factory_id,
        sensor_id,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        base_qs = SensorData.objects.filter(sensor=sensor).order_by("-timestamp")
        queryset = controller.filter_queryset(base_qs, request.query_params)
        queryset = paginate_queryset(queryset, request.query_params)
        return ApiResponse.ok({"items": SensorDataSerializer(queryset, many=True).data})

    @extend_schema(
        request=SensorDataSerializer,
        responses={201: SensorDataSerializer},
        auth=[{"ApiKeyAuth": []}],  # 指定 Swagger 這支 POST 使用 X-API-Key
        examples=[
            OpenApiExample(
                name="預設感測器數值範例",
                summary="用電負載量測上傳",
                value={
                    "timestamp": "2026-11-02T00:00:00Z",
                    "data_type": "Historical Electricity Load (kW)",
                    "value": 2108.84,
                },
                request_only=True,
            ),
        ],
    )
    def post(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        serializer = SensorDataSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 自動由 PostgreSQL Sequence 取得唯一編號，不會撞號
        new_id = next_seq_index("sensor_data_seq", "D")
        serializer.save(data_index=new_id, sensor=sensor)  # 請確認你的 PK 欄位名稱是否為 data_index
        return ApiResponse.created(serializer.data)