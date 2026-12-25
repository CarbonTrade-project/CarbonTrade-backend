from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Log, Sensor, SensorData

from .swagger_examples import LOG_EXAMPLES, SENSOR_DATA_EXAMPLES, SENSOR_EXAMPLES

# 掛載swagger的範例
@extend_schema_serializer(examples=SENSOR_EXAMPLES)
# ModelSerializer自動去讀取 models.py 裡 Sensor 模型的欄位定義，自動生成對應的資料驗證規則與轉換邏輯
class SensorSerializer(serializers.ModelSerializer):
    # 具有序列化與反序列化的能力
    class Meta:
        model = Sensor
        # 可設定能改的欄位["id", "name", "status"]
        fields = "__all__" # 告訴 DRF 要將 Sensor 資料表裡的所有欄位都包含進來，全部欄位都開放轉換


# 廠區頁面用：欄位名稱依前端 docs/api-contract.md 的 SensorDetailsDto
# 例外：廠牌型號維持一欄 brand_model（組員決定由前端配合修改）
# source= 表示「這個 JSON 欄位對應到資料庫的哪一欄」
class FactorySensorSerializer(serializers.ModelSerializer):
    sensor_id = serializers.CharField(source="sensor_index", max_length=10)
    factory_id = serializers.CharField(read_only=True)
    manufacturer_model = serializers.CharField(source="brand_model", allow_blank=True, required=False)
    measurement_range = serializers.CharField(source="data_range", allow_blank=True, required=False)
    notes = serializers.CharField(source="remark", allow_blank=True, required=False)

    class Meta:
        model = Sensor
        fields = ["sensor_id", "factory_id", "manufacturer_model", "measurement_range", "notes"]

    def validate_sensor_id(self, value):
        # 新增時才檢查：感測器編號是主鍵，不能和現有的重複
        # self.instance 是 None 代表「新增」；有值代表「修改」
        if self.instance is None and Sensor.objects.filter(pk=value).exists():
            raise serializers.ValidationError("感測器編號已存在。")
        return value

    def update(self, instance, validated_data):
        # 修改時不允許改感測器編號（主鍵），有傳也忽略
        validated_data.pop("sensor_index", None)
        return super().update(instance, validated_data)


@extend_schema_serializer(examples=SENSOR_DATA_EXAMPLES)
class SensorDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorData
        fields = "__all__"  # 保留你原本的 fields 設定即可
        read_only_fields = ["data_index", "sensor"]


@extend_schema_serializer(examples=LOG_EXAMPLES)
class LogSerializer(serializers.ModelSerializer):
    log_id = serializers.CharField(source="log_index", read_only=True)
    sensor_id = serializers.CharField(read_only=True)
    timestamp = serializers.DateTimeField(format="%Y-%m-%d %H:%M")
    log_type = serializers.SerializerMethodField()
    text = serializers.CharField(source="content")

    class Meta:
        model = Log
        fields = ["log_id", "sensor_id", "timestamp", "log_type", "text"]

    def get_log_type(self, obj):
        return "INFO"
