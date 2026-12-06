from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Log, Sensor, SensorData

from .swagger_examples import LOG_EXAMPLES, SENSOR_DATA_EXAMPLES, SENSOR_EXAMPLES


@extend_schema_serializer(examples=SENSOR_EXAMPLES)
class SensorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sensor
        fields = "__all__"


@extend_schema_serializer(examples=SENSOR_DATA_EXAMPLES)
class SensorDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = SensorData
        fields = "__all__"


@extend_schema_serializer(examples=LOG_EXAMPLES)
class LogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Log
        fields = "__all__"
