from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.models import Employee, Factory, CarbonTradingRecord

from .swagger_examples import EMPLOYEE_EXAMPLES, FACTORY_EXAMPLES


@extend_schema_serializer(examples=FACTORY_EXAMPLES)
class FactorySerializer(serializers.ModelSerializer):
    factory_id = serializers.CharField(source="factory_index")
    carbon_balance = serializers.FloatField(source="remaining_carbon_quota")
    latest_sale = serializers.SerializerMethodField()

    class Meta:
        model = Factory
        fields = ["factory_id", "name", "carbon_balance", "latest_sale"]

    def get_latest_sale(self, obj):
        # 取得該工廠最新一筆碳交易紀錄
        # 注意：如果你的 CarbonTradingRecord 外鍵有設定 related_name="trading_records"，請將下方的 carbontradingrecord_set 換成 trading_records
        latest = CarbonTradingRecord.objects.filter(factory=obj).order_by("-traded_at").first()
        if not latest:
            return None
        return {
            "transaction_time": latest.traded_at.strftime("%Y-%m-%d %H:%M"),
            "quantity_sold": float(latest.amount),
        }


@extend_schema_serializer(examples=EMPLOYEE_EXAMPLES)
class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"
