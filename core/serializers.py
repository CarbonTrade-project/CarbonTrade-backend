from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers
from .models import (
    CarbonTradingRecord,
    Detection,
    Employee,
    Error,
    Exchange,
    Factory,
    Handling,
    Log,
    Sensor,
    SensorData,
)
from .swagger_examples import (
    CARBON_TRADING_RECORD_EXAMPLES,
    DETECTION_EXAMPLES,
    EMPLOYEE_EXAMPLES,
    ERROR_EXAMPLES,
    EXCHANGE_EXAMPLES,
    FACTORY_EXAMPLES,
    HANDLING_EXAMPLES,
    LOG_EXAMPLES,
    SENSOR_DATA_EXAMPLES,
    SENSOR_EXAMPLES,
)


@extend_schema_serializer(examples=FACTORY_EXAMPLES)
class FactorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Factory
        fields = "__all__"


@extend_schema_serializer(examples=SENSOR_EXAMPLES)
class SensorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sensor
        fields = "__all__"


@extend_schema_serializer(examples=EMPLOYEE_EXAMPLES)
class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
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


@extend_schema_serializer(examples=ERROR_EXAMPLES)
class ErrorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Error
        fields = "__all__"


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


@extend_schema_serializer(examples=EXCHANGE_EXAMPLES)
class ExchangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exchange
        fields = "__all__"


@extend_schema_serializer(examples=CARBON_TRADING_RECORD_EXAMPLES)
class CarbonTradingRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarbonTradingRecord
        fields = "__all__"