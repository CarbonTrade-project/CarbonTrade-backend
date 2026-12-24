from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.permissions import IsFactoryOwnerOrReadOnly
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Factory, Log, Sensor, SensorData

from .serializers import (
    FactorySensorSerializer,
    LogSerializer,
    SensorDataSerializer,
    SensorSerializer,
)


class SensorListAPIView(APIView):
    # @extend_schema是讓後端API UI介面能夠操控哪些參數
    @extend_schema(parameters=PAGINATION_PARAMS, responses=SensorSerializer(many=True))
    # 全域依賴容器(Container)自動注入 BaseTableController 實例
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        # 通用資料表邏輯控制器：處理動態查詢參數過濾
        queryset = controller.filter_queryset(
            Sensor.objects.all(),  # 取得Sensor所有資料, 尚未真正連線資料庫, 只是在定義查詢範圍
            request.query_params,  # 取得url後面?後的參數, 解析為QueryDict
        )
        # 復原分頁與每頁資料筆數
        queryset = paginate_queryset(queryset, request.query_params)
        # 支援資料庫物件與網路傳輸格式間轉換，many=True 告訴序列化器傳入的是多筆資料清單而非單一物件, 所以回傳會是陣列
        serializer = SensorSerializer(queryset, many=True)
        return Response({"items": serializer.data})

    # 新增一筆資料
    @extend_schema(request=SensorSerializer, responses=SensorSerializer)
    def post(self, request):
        # 獲取?後的資料, 並反序列化
        serializer = SensorSerializer(data=request.data)
        # 檢查一遍數字欄位沒被填成文字....
        serializer.is_valid(raise_exception=True)
        # 寫入資料庫
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# 針對特定感測器做查詢(GET)、修改/更新(PUT)與刪除(DELETE)
class SensorDetailAPIView(APIView):
    # 單筆查詢，單一資料庫物件，回傳的是json, pk是primary key
    @extend_schema(responses=SensorSerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Sensor, pk=pk)
        return Response(SensorSerializer(instance).data)

    # 單筆全部更改
    @extend_schema(request=SensorSerializer, responses=SensorSerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Sensor, pk=pk)
        # 一樣，反序列化然後驗證存到資料庫
        serializer = SensorSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # 單筆刪除
    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        get_object_or_404(Sensor, pk=pk).delete()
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
        return Response({"items": SensorDataSerializer(queryset, many=True).data})


class LogListAPIView(APIView):
    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(parameters=PAGINATION_PARAMS, responses=LogSerializer(many=True))
    @inject
    def get(
        self,
        request,
        factory_id=None,
        sensor_id=None,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        base_qs = Log.objects.all().order_by("-timestamp")
        if factory_id and sensor_id:
            sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
            base_qs = base_qs.filter(sensor=sensor)

        queryset = controller.filter_queryset(base_qs, request.query_params)
        queryset = paginate_queryset(queryset, request.query_params)
        return Response({"items": LogSerializer(queryset, many=True).data})

    @extend_schema(request=LogSerializer, responses={201: LogSerializer})
    def post(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        serializer = LogSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_id = request.data.get("log_id") or f"L{Log.objects.count() + 1:09d}"
        serializer.save(log_index=new_id, sensor=sensor)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(request=LogSerializer, responses=LogSerializer)
    def patch(self, request, factory_id, sensor_id, log_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        log = get_object_or_404(Log, pk=log_id, sensor=sensor)
        serializer = LogSerializer(log, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# ===== 廠區頁面：某間工廠底下的感測器 =====


class FactorySensorListAPIView(APIView):
    """
    GET  /api/v1/factories/<factory_id>/sensors：列出這間工廠的全部感測器
    POST /api/v1/factories/<factory_id>/sensors：新增感測器（只限這間工廠的負責人）
    """

    # 設定 permission_classes 會蓋掉全域預設，所以要再寫一次 IsAuthenticated
    # IsAuthenticated：一定要登入；IsFactoryOwnerOrReadOnly：寫入時要是這間工廠的負責人
    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(responses=FactorySensorSerializer(many=True))
    def get(self, request, factory_id):
        # 工廠不存在 → 404；前端收到 404 會顯示成空清單
        factory = get_object_or_404(Factory, pk=factory_id)
        sensors = Sensor.objects.filter(factory=factory).order_by("sensor_index")
        return Response({"items": FactorySensorSerializer(sensors, many=True).data})

    @extend_schema(request=FactorySensorSerializer, responses={201: FactorySensorSerializer})
    def post(self, request, factory_id):
        factory = get_object_or_404(Factory, pk=factory_id)
        serializer = FactorySensorSerializer(data=request.data)
        # 驗證失敗（必填欄位空白、編號重複）→ 400
        serializer.is_valid(raise_exception=True)
        # 工廠由網址決定，不讓前端自己填
        serializer.save(factory=factory)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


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
        return Response(FactorySensorSerializer(sensor).data)

    @extend_schema(request=FactorySensorSerializer, responses=FactorySensorSerializer)
    def patch(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        # partial=True：只更新有傳來的欄位，沒傳的保持原樣
        serializer = FactorySensorSerializer(sensor, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, factory_id, sensor_id):
        sensor = get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        # 注意：models 設定 on_delete=CASCADE，這個感測器的量測資料、日誌也會一起刪除
        sensor.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
