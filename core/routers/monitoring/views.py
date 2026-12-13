from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Log, Sensor, SensorData

from .serializers import LogSerializer, SensorDataSerializer, SensorSerializer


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
            Sensor.objects.all(), # 取得Sensor所有資料, 尚未真正連線資料庫, 只是在定義查詢範圍
            request.query_params  # 取得url後面?後的參數, 解析為QueryDict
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
    @extend_schema(parameters=PAGINATION_PARAMS, responses=LogSerializer(many=True))
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        queryset = controller.filter_queryset(Log.objects.all(), request.query_params)
        queryset = paginate_queryset(queryset, request.query_params)
        return Response({"items": LogSerializer(queryset, many=True).data})
