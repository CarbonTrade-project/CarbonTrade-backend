from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Employee, Factory

from .swagger_examples import EMPLOYEE_EXAMPLES, FACTORY_EXAMPLES


@extend_schema_serializer(examples=FACTORY_EXAMPLES)
class FactorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Factory
        fields = "__all__"


@extend_schema_serializer(examples=EMPLOYEE_EXAMPLES)
class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"
