from django.db import transaction
from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Detection, Employee, Error, Handling

from .swagger_examples import DETECTION_EXAMPLES, ERROR_EXAMPLES, HANDLING_EXAMPLES


class HandlerEmployeeIdsField(serializers.ListField):
    """處理人員的員工編號清單。讀取時從 handling 表取得，寫入時由 ErrorSerializer 存進 handling 表"""

    child = serializers.CharField()

    def get_attribute(self, instance):
        return [h.employee_id for h in instance.handlings.all()]


@extend_schema_serializer(examples=ERROR_EXAMPLES)
class ErrorSerializer(serializers.ModelSerializer):
    anomaly_id = serializers.CharField(source="error_index", read_only=True)
    factory_id = serializers.SerializerMethodField()
    sensor_id = serializers.SerializerMethodField()
    type = serializers.CharField(source="error_type")
    handling_status = serializers.IntegerField(source="is_handled", required=False)
    log_ids = serializers.SerializerMethodField()
    handler_employee_ids = HandlerEmployeeIdsField(required=False)
    updated_by = serializers.SerializerMethodField()

    class Meta:
        model = Error
        fields = [
            "anomaly_id",
            "factory_id",
            "sensor_id",
            "type",
            "description",
            "event",
            "handling_status",
            "log_ids",
            "handler_employee_ids",
            "updated_by",
        ]

    def get_factory_id(self, obj):
        return self.context.get("factory_id", "")

    def get_sensor_id(self, obj):
        # 單一感測器查詢有傳 context 時，直接用 context 的
        if "sensor_id" in self.context:
            return self.context["sensor_id"]
        # 工廠層級查詢時，從 detections -> log 抓出 sensor_id
        first_detection = obj.detections.select_related("log").first()
        if first_detection and first_detection.log:
            return first_detection.log.sensor_id
        return ""

    def get_handling_status(self, obj):
        return 1 if obj.is_handled else 0

    def get_log_ids(self, obj):
        return [d.log_id for d in obj.detections.all()]

    def validate_handler_employee_ids(self, value):
        ids = list(dict.fromkeys(value))  # 去掉重複的編號
        # 處理人員必須是這間工廠的員工
        found = set(
            Employee.objects.filter(
                pk__in=ids, factory_id=self.context.get("factory_id")
            ).values_list("pk", flat=True)
        )
        missing = [i for i in ids if i not in found]
        if missing:
            raise serializers.ValidationError(f"這間工廠沒有這些員工：{'、'.join(missing)}")
        return ids

    @transaction.atomic
    def create(self, validated_data):
        handler_ids = validated_data.pop("handler_employee_ids", None)
        error = super().create(validated_data)
        self._save_handlers(error, handler_ids)
        return error

    @transaction.atomic
    def update(self, instance, validated_data):
        handler_ids = validated_data.pop("handler_employee_ids", None)
        error = super().update(instance, validated_data)
        self._save_handlers(error, handler_ids)
        return error

    def _save_handlers(self, error, handler_ids):
        # None 代表沒有傳這個欄位，保持原本的處理人員；傳 [] 則是清空
        if handler_ids is None:
            return
        # 以傳來的清單為準：不在清單裡的移除，還沒有的新增
        error.handlings.exclude(employee_id__in=handler_ids).delete()
        existing = set(error.handlings.values_list("employee_id", flat=True))
        Handling.objects.bulk_create(
            Handling(error=error, employee_id=i) for i in handler_ids if i not in existing
        )

    def get_updated_by(self, obj):
        return getattr(obj, "updated_by", "") or ""


@extend_schema_serializer(examples=DETECTION_EXAMPLES)
class DetectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Detection
        fields = "__all__"


@extend_schema_serializer(examples=HANDLING_EXAMPLES)
class HandlingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Handling
        fields = "__all__"
