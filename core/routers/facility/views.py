from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Employee, Factory, CarbonTradingRecord

from .serializers import (
    EmployeeSerializer,
    FactoryEmployeeSerializer,
    FactorySaleSerializer,
    FactorySerializer,
)
from rest_framework.permissions import AllowAny, IsAuthenticated

from django.db import connection, reset_queries
import time

class FactoryListAPIView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]
    
    # 定義操控哪些參數
    @extend_schema(
        parameters=PAGINATION_PARAMS
        + [
            OpenApiParameter(name="factory_index", type=str, description="工廠編號"),
            OpenApiParameter(name="name", type=str, description="工廠名稱"),
            OpenApiParameter(name="purpose", type=str, description="用途"),
        ],
        responses=FactorySerializer(many=True),
    )
    # 全域依賴容器(Container)自動注入 BaseTableController 實例
    @inject
    def get(
        self,
        request,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        reset_queries()
        start = time.time()
        base_qs = Factory.objects.all().prefetch_related("trading_records")
        # 通用資料表邏輯控制器：處理動態查詢參數過濾
        queryset = controller.filter_queryset(base_qs, request.query_params)
        # 復原分頁與每頁資料筆數
        queryset = paginate_queryset(queryset, request.query_params)
        # 支援資料庫物件與網路傳輸格式間轉換，many=True 告訴序列化器傳入的是多筆資料清單而非單一物件, 所以回傳會是陣列
        serializer = FactorySerializer(queryset, many=True)
        # 測試為何查詢這麼慢
        # data = serializer.data
        # print(f"=== factories 查詢耗時: {time.time() - start:.3f}s | SQL 總次數: {len(connection.queries)} ===")
        # for i, q in enumerate(connection.queries, 1):
        #     print(f"  [{i}] ({q['time']}s) {q['sql'][:120]}")
        # return Response({"items": data})
        return Response({"items": serializer.data})

    # 新增一筆資料
    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def post(self, request):
        # 獲取?後的資料, 並反序列化
        serializer = FactorySerializer(data=request.data)
        # 檢查一遍欄位
        serializer.is_valid(raise_exception=True)
        # 寫入資料庫
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

# 針對特定廠房做查詢(GET)、全部更改(PUT)、部分更改(patch)與刪除(DELETE)
class FactoryDetailAPIView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]
    # 單筆查詢
    @extend_schema(responses=FactorySerializer)
    def get(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance)
        return Response(serializer.data)

    # 單筆全部更改
    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def put(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        serializer = FactorySerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # 單筆部分更改，為了修改剩餘炭餘額
    @extend_schema(request=FactorySerializer, responses=FactorySerializer)
    def patch(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        # partial=True DRF 會關閉必填欄位檢查
        serializer = FactorySerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    # 單筆刪除
    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        instance = get_object_or_404(Factory, pk=pk)
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class FactorySaleListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, factory_id):
        factory = get_object_or_404(Factory, pk=factory_id)
        # select_related('exchange') 可避免 N+1 查詢；依契約建議由新到舊排序
        sales = (
            CarbonTradingRecord.objects.filter(factory=factory)
            .select_related("exchange")
            .order_by("-traded_at")
        )
        serializer = FactorySaleSerializer(sales, many=True)
        return Response({"items": serializer.data})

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
        return Response({"items": EmployeeSerializer(queryset, many=True).data})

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
        return Response({"items": EmployeeSerializer(instance).data})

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



# ===== 廠區頁面：某間工廠底下的員工 =====

class FactoryEmployeeListAPIView(APIView):
    """GET /api/v1/factories/<factory_id>/employees：列出這間工廠的全部員工"""

    @extend_schema(responses=FactoryEmployeeSerializer(many=True))
    def get(self, request, factory_id):
        # 工廠不存在 → 404；前端收到 404 會顯示成空清單
        factory = get_object_or_404(Factory, pk=factory_id)
        employees = Employee.objects.filter(factory=factory).order_by("employee_index")
        return Response({"items": FactoryEmployeeSerializer(employees, many=True).data})
