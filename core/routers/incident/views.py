from dependency_injector.wiring import Provide, inject
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db import connection
from core.common.controllers import BaseTableController
from core.common.exceptions import ApiResponse
from core.common.pagination import PAGINATION_PARAMS, paginate_queryset
from core.common.search import SEARCH_PARAM, search_queryset
from core.common.permissions import HasValidFactoryApiKey, IsFactoryOwnerOrReadOnly
from core.containers import Container
from core.models import Detection, Error, Handling, Sensor, FactoryApiKey, Factory, Employee

from .serializers import DetectionSerializer, ErrorSerializer, HandlingSerializer

def next_seq_index(seq_name: str, prefix: str, width: int = 9) -> str:
    """透過 PostgreSQL Sequence 安全發號，多感測器併發絕對不重複"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT nextval(%s)", [seq_name])
        num = cursor.fetchone()[0]
    return f"{prefix}{num:0{width}d}"

@extend_schema(tags=["Error"])
class ErrorListAPIView(APIView):
    def get_authenticators(self):
        # POST 時關閉 JWT 驗證（只用 X-API-Key）
        if self.request and self.request.method == "POST":
            return []
        return super().get_authenticators()

    def get_permissions(self):
        if self.request.method == "POST":
            return [HasValidFactoryApiKey()]
        return [IsAuthenticated(), IsFactoryOwnerOrReadOnly()]

    @extend_schema(parameters=[*PAGINATION_PARAMS, SEARCH_PARAM], responses=ErrorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        factory_id,
        sensor_id,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)

        base_qs = (
            Error.objects.filter(detections__log__sensor_id=sensor_id)
            .distinct()
            .prefetch_related("detections", "handlings")
        )
        queryset = controller.filter_queryset(base_qs, request.query_params)

        # ?q=文字：搜尋異常編號、感測器編號、類型、描述
        queryset = search_queryset(
            queryset,
            request.query_params,
            ["error_index", "detections__log__sensor__sensor_index", "error_type", "description"],
        )

        queryset = paginate_queryset(queryset, request.query_params)
        serializer = ErrorSerializer(
            queryset,
            many=True,
            context={"factory_id": factory_id, "sensor_id": sensor_id},
        )
        return ApiResponse.ok({"items": serializer.data})

    # CREATE SEQUENCE IF NOT EXISTS error_seq START WITH 22;
    # SELECT setval('error_seq', 22, false);
    @extend_schema(
        request=ErrorSerializer,
        responses={201: ErrorSerializer},
        auth=[{"ApiKeyAuth": []}],
        examples=[
            OpenApiExample(
                name="預設異常範例",
                summary="感測器異常上報",
                value={
                    "type": "資料範圍",
                    "description": "Voltage Level大於250",
                    "event": "功率因數改善電容器誤投入造成電壓突升",
                    "handling_status": 0,
                },
                request_only=True,
            ),
        ],
    )
    def post(self, request, factory_id, sensor_id):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        serializer = ErrorSerializer(
            data=request.data,
            context={"factory_id": factory_id, "sensor_id": sensor_id},
        )
        serializer.is_valid(raise_exception=True)

        # 自動由 PostgreSQL Sequence 取得唯一異常編號（需先在 Neon 建 error_seq）
        new_id = next_seq_index("error_seq", "E")
        serializer.save(error_index=new_id)
        return ApiResponse.created(serializer.data)

@extend_schema(tags=["Error"])
class ErrorDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=ErrorSerializer)
    def get(self, request, factory_id, sensor_id, pk):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        instance = get_object_or_404(Error, pk=pk)
        return ApiResponse.ok(
            ErrorSerializer(
                instance, context={"factory_id": factory_id, "sensor_id": sensor_id}
            ).data
        )

    @extend_schema(request=ErrorSerializer, responses=ErrorSerializer)
    def patch(self, request, factory_id, sensor_id, pk):
        get_object_or_404(Sensor, pk=sensor_id, factory_id=factory_id)
        instance = get_object_or_404(Error, pk=pk)

        data = request.data.copy()
        handling_status = str(data.get("handling_status"))
        emp = Employee.objects.filter(user=request.user, factory_id=factory_id).first()

        if handling_status in ("1", "true", "True"):
            # 改為「已處理」：自動填入目前登入的員工編號
            if emp:
                data["handler_employee_ids"] = emp.employee_index
        elif handling_status in ("0", "false", "False"):
            # 改回「未處理」：清空最後處理人員
            data["handler_employee_ids"] = None

        serializer = ErrorSerializer(
            instance,
            data=data,
            partial=True,
            context={"factory_id": factory_id, "sensor_id": sensor_id},
        )
        serializer.is_valid(raise_exception=True)
        error = serializer.save()

        # 只有在「已處理 (1)」時，才同步在 handling 表新增紀錄
        if handling_status in ("1", "true", "True") and emp:
            Handling.objects.get_or_create(error=error, employee=emp)

        return ApiResponse.ok(serializer.data)

@extend_schema(tags=["Detections"])
class DetectionListAPIView(APIView):
    def get_authenticators(self):
        if self.request and self.request.method == "POST":
            return []
        return super().get_authenticators()

    def get_permissions(self):
        if self.request.method == "POST":
            return [HasValidFactoryApiKey()]
        return [IsAuthenticated()]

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
        return ApiResponse.ok({"items": DetectionSerializer(queryset, many=True).data})

    @extend_schema(
        request=DetectionSerializer,
        responses={201: DetectionSerializer},
        auth=[{"ApiKeyAuth": []}],
        examples=[
            OpenApiExample(
                name="預設發現範例",
                summary="將日誌與異常建立關聯",
                value={
                    "log": "L000001545",
                    "error": "E000000022",
                },
                request_only=True,
            ),
        ],
    )
    def post(self, request):
        serializer = DetectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return ApiResponse.created(serializer.data)

@extend_schema(tags=["Error"])
class FactoryErrorListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=[*PAGINATION_PARAMS, SEARCH_PARAM], responses=ErrorSerializer(many=True))
    @inject
    def get(
        self,
        request,
        factory_id,
        controller: BaseTableController = Provide[Container.base_controller],
    ):
        get_object_or_404(Factory, pk=factory_id)

        base_qs = (
            Error.objects.filter(detections__log__sensor__factory_id=factory_id)
            .distinct()
            .prefetch_related("detections__log__sensor", "handlings")
        )
        queryset = controller.filter_queryset(base_qs, request.query_params)
        queryset = search_queryset(
            queryset,
            request.query_params,
            ["error_index", "detections__log__sensor__sensor_index", "error_type", "description"],
        )

        items = []
        for error in queryset:
            # 找出這筆異常在「目前這間工廠」涉及哪些感測器（保持排序穩定）
            sensor_ids = sorted({
                det.log.sensor_id
                for det in error.detections.all()
                if det.log and det.log.sensor.factory_id == factory_id
            })

            for sensor_id in sensor_ids:
                data = ErrorSerializer(
                    error,
                    context={"factory_id": factory_id, "sensor_id": sensor_id},
                ).data
                # 確保只回傳「這顆感測器」對應的 log_ids
                data["sensor_id"] = sensor_id
                data["log_ids"] = [
                    det.log_id
                    for det in error.detections.all()
                    if det.log and det.log.sensor_id == sensor_id
                ]
                items.append(data)

        return ApiResponse.ok({"items": items})