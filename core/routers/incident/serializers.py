from django.db import transaction
from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Detection, Employee, Error, Handling

from .swagger_examples import DETECTION_EXAMPLES, ERROR_EXAMPLES, HANDLING_EXAMPLES




@extend_schema_serializer(examples=ERROR_EXAMPLES)
class ErrorSerializer(serializers.ModelSerializer):
    anomaly_id = serializers.CharField(source="error_index", read_only=True)
    factory_id = serializers.SerializerMethodField()
    sensor_id = serializers.SerializerMethodField()
    type = serializers.CharField(source="error_type")
    handling_status = serializers.IntegerField(source="is_handled", required=False)
    log_ids = serializers.SerializerMethodField()
    # 1. 改成單一字串欄位（允許 null 或空字串）
    handler_employee_ids = serializers.CharField(
        required=False,
        allow_null=True,
        allow_blank=True,
    )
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
        if "sensor_id" in self.context:
            return self.context["sensor_id"]
        first_detection = obj.detections.select_related("log").first()
        if first_detection and first_detection.log:
            return first_detection.log.sensor_id
        return ""

    def get_handling_status(self, obj):
        return 1 if obj.is_handled else 0

    def get_log_ids(self, obj):
        return [d.log_id for d in obj.detections.all()]

    # 2. 驗證改成檢查單一員工編號是否屬於這間工廠
    def validate_handler_employee_ids(self, value):
        if not value:
            return None
        emp_id = value.strip()
        exists = Employee.objects.filter(
            pk=emp_id, factory_id=self.context.get("factory_id")
        ).exists()
        if not exists:
            raise serializers.ValidationError(f"這間工廠沒有這個員工：{emp_id}")
        return emp_id

    def validate(self, attrs):
        # 取得這次傳入的值；如果是 PATCH 沒傳某個欄位，就沿用資料庫原本的值
        is_handled = attrs.get("is_handled", getattr(self.instance, "is_handled", False))
        handler_id = attrs.get(
            "handler_employee_ids",
            getattr(self.instance, "handler_employee_ids", None),
        )

        # 如果是「未處理」狀態，就不允許指定處理人員
        if not is_handled and handler_id:
            raise serializers.ValidationError(
                {"handler_employee_ids": "異常尚未處理（is_handled 為 false）時，不能指定處理人員。"}
            )
        return attrs

    def get_updated_by(self, obj):
        if obj.handler_employee_ids:
            emp = Employee.objects.filter(pk=obj.handler_employee_ids).first()
            return emp.name if emp else obj.handler_employee_ids
        return ""
    
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        val = data.get("handler_employee_ids")
        # 前端預期陣列：有值就包成 ["P000000063"]，沒值（None 或空字串）就回傳 []
        data["handler_employee_ids"] = [val] if val else []
        return data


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
