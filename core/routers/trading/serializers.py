from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import CarbonTradingRecord, Exchange

from .swagger_examples import CARBON_TRADING_RECORD_EXAMPLES, EXCHANGE_EXAMPLES


class ExchangeSerializer(serializers.ModelSerializer):
    exchange_id = serializers.CharField(source="name")

    class Meta:
        model = Exchange
        fields = ["exchange_id", "name", "country", "currency"]


@extend_schema_serializer(examples=CARBON_TRADING_RECORD_EXAMPLES)
class CarbonTradingRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarbonTradingRecord
        fields = "__all__"
