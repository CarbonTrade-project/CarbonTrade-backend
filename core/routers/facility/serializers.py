from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Employee, Factory, CarbonTradingRecord

from .swagger_examples import EMPLOYEE_EXAMPLES, FACTORY_EXAMPLES


@extend_schema_serializer(examples=FACTORY_EXAMPLES)
class FactorySerializer(serializers.ModelSerializer):
    factory_id = serializers.CharField(source="factory_index", max_length=10)
    carbon_balance = serializers.FloatField(source="remaining_carbon_quota")
    latest_sale = serializers.SerializerMethodField()

    class Meta:
        model = Factory
        fields = [
            "factory_id",
            "name",
            "address",
            "purpose",
            "carbon_balance",
            "latest_sale",
        ]

    def get_latest_sale(self, obj):
        # 直接讀取 view 中 prefetch_related 載入的快取，0 次額外 SQL
        records = list(obj.trading_records.all())  # 若沒有設定 related_name，請改用 carbontradingrecord_set
        if not records:
            return None
        # 在 Python 中直接取交易時間最新的一筆
        latest = max(records, key=lambda r: r.traded_at)
        return {
            "transaction_time": latest.traded_at.strftime("%Y-%m-%d %H:%M"),
            "quantity_sold": float(latest.amount),
        }


class FactorySaleSerializer(serializers.ModelSerializer):
    sale_id = serializers.CharField(source="record_index")
    factory_id = serializers.CharField(source="factory.factory_index")
    transaction_time = serializers.DateTimeField(source="traded_at", format="%Y-%m-%d %H:%M")
    quantity_sold = serializers.FloatField(source="amount")
    unit_price = serializers.FloatField()
    currency = serializers.CharField(source="exchange.currency")
    payment_status = serializers.SerializerMethodField()
    exchange_id = serializers.CharField(source="exchange.name")
    exchange_name = serializers.CharField(source="exchange.name")

    class Meta:
        model = CarbonTradingRecord
        fields = [
            "sale_id",
            "factory_id",
            "transaction_time",
            "quantity_sold",
            "unit_price",
            "currency",
            "payment_status",
            "exchange_id",
            "exchange_name",
        ]

    def get_payment_status(self, obj):
        return "received" if obj.is_paid else "pending"

@extend_schema_serializer(examples=EMPLOYEE_EXAMPLES)
class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"
