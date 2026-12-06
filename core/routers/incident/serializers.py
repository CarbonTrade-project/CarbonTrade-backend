from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Detection, Error, Handling

from .swagger_examples import DETECTION_EXAMPLES, ERROR_EXAMPLES, HANDLING_EXAMPLES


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
