from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Detection, Error, Handling

from .swagger_examples import DETECTION_EXAMPLES, ERROR_EXAMPLES, HANDLING_EXAMPLES


@extend_schema_serializer(examples=ERROR_EXAMPLES)
class ErrorSerializer(serializers.ModelSerializer):
    anomaly_id = serializers.CharField(source="error_index", read_only=True)
    factory_id = serializers.SerializerMethodField()
    sensor_id = serializers.SerializerMethodField()
    type = serializers.CharField(source="error_type")
    handling_status = serializers.IntegerField(source="is_handled", required=False)
    log_ids = serializers.SerializerMethodField()
    handler_employee_ids = serializers.SerializerMethodField()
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

    def get_handler_employee_ids(self, obj):
        return [h.employee_id for h in obj.handlings.all()]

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
