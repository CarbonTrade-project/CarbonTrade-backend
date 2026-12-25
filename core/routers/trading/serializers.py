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
        extra_kwargs = {
            "amount": {
                "min_value": 1,
                "error_messages": {"min_value": "交易數量必須大於 0。"},
            },
        }

    def validate_record_index(self, value):
        # 交易編號是主鍵，修改時不能更換，否則會變成新增另一筆
        if self.instance is not None and value != self.instance.pk:
            raise serializers.ValidationError("交易編號不能修改。")
        return value

    def validate_factory(self, value):
        # 不能把交易改到別間工廠
        if self.instance is not None and value.pk != self.instance.factory_id:
            raise serializers.ValidationError("交易所屬的工廠不能修改。")
        return value
