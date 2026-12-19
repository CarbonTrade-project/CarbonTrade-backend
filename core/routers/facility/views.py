from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from core.common.controllers import BaseTableController
from core.common.permissions import IsFactoryOwner, IsFactoryOwnerOrReadOnly
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.containers import Container
from core.models import Employee, Factory, CarbonTradingRecord, User

from core.routers.auth.serializers import UserSerializer

from .serializers import (
    EmployeeSerializer,
    FactoryEmployeeSerializer,
    FactorySaleSerializer,
    FactorySerializer,
)
from rest_framework.permissions import AllowAny, IsAuthenticated

from django.db import connection, reset_queries, transaction
from django.db.models import Q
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

def next_employee_index():
    """產生下一個員工編號：P + 9 位數字，例如 P000000061"""
    numbers = [
        int(index[1:])
        for index in Employee.objects.filter(employee_index__startswith="P")
        .values_list("employee_index", flat=True)
        if index[1:].isdigit()
    ]
    return f"P{max(numbers, default=0) + 1:09d}"


def find_employee_account(value):
    """前端傳來的 employee_user_id 是帳號的 id；也接受直接傳 username"""
    condition = Q(username=value)
    if str(value).isdigit():
        condition |= Q(pk=int(value))
    return User.objects.filter(condition).first()


class FactoryEmployeeListAPIView(APIView):
    """
    GET  /api/v1/factories/<factory_id>/employees：列出這間工廠的全部員工
    POST /api/v1/factories/<factory_id>/employees：新增員工（只限這間工廠的負責人）
    """

    # 設定 permission_classes 會蓋掉全域預設，所以要再寫一次 IsAuthenticated
    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(responses=FactoryEmployeeSerializer(many=True))
    def get(self, request, factory_id):
        # 工廠不存在 → 404；前端收到 404 會顯示成空清單
        factory = get_object_or_404(Factory, pk=factory_id)
        employees = Employee.objects.filter(factory=factory).order_by("employee_index")
        return Response({"items": FactoryEmployeeSerializer(employees, many=True).data})

    @extend_schema(request=FactoryEmployeeSerializer, responses={201: FactoryEmployeeSerializer})
    def post(self, request, factory_id):
        factory = get_object_or_404(Factory, pk=factory_id)

        # 情況一（前端畫面實際使用）：傳 employee_user_id，把「已註冊的員工帳號」加進工廠
        if "employee_user_id" in request.data:
            return self._add_from_account(factory, request.data["employee_user_id"])

        # 情況二（API 文件的格式）：直接傳姓名、職稱、電話，建立沒有帳號的員工資料
        serializer = FactoryEmployeeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        index = serializer.validated_data.get("employee_index") or next_employee_index()
        serializer.save(factory=factory, employee_index=index)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _add_from_account(self, factory, employee_user_id):
        account = find_employee_account(employee_user_id)
        if account is None or account.role != "employee":
            raise ValidationError({"employee_user_id": "找不到這個員工帳號。"})
        if Employee.objects.filter(factory=factory, user=account).exists():
            raise ValidationError({"employee_user_id": "這個帳號已經是這間工廠的員工。"})

        # transaction.atomic：兩件事要嘛都成功、要嘛都不做，避免只做一半
        with transaction.atomic():
            # 1. employees 表新增一筆，姓名、職稱、電話從帳號資料複製（依欄位長度截斷）
            employee = Employee.objects.create(
                employee_index=next_employee_index(),
                name=(account.display_name or account.username)[:100],
                title=account.job_title[:20],
                phone=account.telephone[:10],
                factory=factory,
                user=account,
            )
            # 2. 帳號加上這間工廠的權限，登入後就能看到工廠內部資料
            account.assigned_factories.add(factory)

        return Response(FactoryEmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)


class FactoryEmployeeDetailAPIView(APIView):
    """
    GET    /api/v1/factories/<factory_id>/employees/<employee_id>：查詢單一員工
    PATCH  /api/v1/factories/<factory_id>/employees/<employee_id>：修改（只限負責人）
    DELETE /api/v1/factories/<factory_id>/employees/<employee_id>：刪除（只限負責人）
    """

    permission_classes = [IsAuthenticated, IsFactoryOwnerOrReadOnly]

    @extend_schema(responses=FactoryEmployeeSerializer)
    def get(self, request, factory_id, employee_id):
        # 員工不存在、或不屬於這間工廠，都回傳 404
        employee = get_object_or_404(Employee, pk=employee_id, factory_id=factory_id)
        return Response(FactoryEmployeeSerializer(employee).data)

    @extend_schema(request=FactoryEmployeeSerializer, responses=FactoryEmployeeSerializer)
    def patch(self, request, factory_id, employee_id):
        employee = get_object_or_404(Employee, pk=employee_id, factory_id=factory_id)
        # partial=True：只更新有傳來的欄位
        serializer = FactoryEmployeeSerializer(employee, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @extend_schema(responses={204: None})
    def delete(self, request, factory_id, employee_id):
        employee = get_object_or_404(Employee, pk=employee_id, factory_id=factory_id)
        account = employee.user
        with transaction.atomic():
            employee.delete()
            # 有連結帳號的話，一起取消這個帳號的工廠權限
            if account is not None:
                account.assigned_factories.remove(factory_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class AvailableEmployeeAPIView(APIView):
    """
    GET /api/v1/factories/<factory_id>/available-employees?query=文字
    搜尋「還沒被指派到任何工廠」的員工帳號，找到回傳一個帳號，找不到回傳 404。
    比對順序（和前端假資料的規則一樣）：先找 id / 帳號完全相同，再找 id / 帳號 / 顯示名稱包含這段文字。
    """

    # 搜尋帳號只有負責人需要，所以連 GET 都只限負責人
    permission_classes = [IsAuthenticated, IsFactoryOwner]

    @extend_schema(
        parameters=[OpenApiParameter("query", str, description="帳號、顯示名稱或 id")],
        responses=UserSerializer,
    )
    def get(self, request, factory_id):
        get_object_or_404(Factory, pk=factory_id)
        query = request.query_params.get("query", "").strip()
        if not query:
            return Response({"detail": "找不到可加入的員工帳號。"}, status=status.HTTP_404_NOT_FOUND)

        available = User.objects.filter(role="employee", assigned_factories__isnull=True)
        exact = Q(username__iexact=query)
        partial = Q(username__icontains=query) | Q(display_name__icontains=query)
        if query.isdigit():
            exact |= Q(pk=int(query))
            partial |= Q(pk=int(query))

        account = (
            available.filter(exact).order_by("pk").first()
            or available.filter(partial).order_by("pk").first()
        )
        if account is None:
            return Response({"detail": "找不到可加入的員工帳號。"}, status=status.HTTP_404_NOT_FOUND)
        return Response(UserSerializer(account).data)
