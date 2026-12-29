from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.common.carbon import ANNUAL_CARBON_QUOTA, with_carbon_balance
from core.models import Employee, Factory, CarbonTradingRecord, FactoryApiKey

from .swagger_examples import EMPLOYEE_EXAMPLES, FACTORY_EXAMPLES


@extend_schema_serializer(examples=FACTORY_EXAMPLES)
class FactorySerializer(serializers.ModelSerializer):
    factory_id = serializers.CharField(source="factory_index", max_length=10)
    # 碳餘額和碳排都是查詢時算出來的（見 core/common/carbon.py），前端傳來的值會忽略
    carbon_balance = serializers.SerializerMethodField()
    carbon_emission = serializers.SerializerMethodField()
    latest_sale = serializers.SerializerMethodField()

    class Meta:
        model = Factory
        fields = [
            "factory_id",
            "name",
            "address",
            "purpose",
            "carbon_balance",
            "carbon_emission",
            "latest_sale",
        ]

    def validate_factory_id(self, value):
        # 工廠編號是主鍵，修改時不能更換，否則會變成新增另一間工廠
        if self.instance is not None and value != self.instance.pk:
            raise serializers.ValidationError("工廠編號不能修改。")
        # 新增時（包含註冊時建立新工廠）編號不能和現有的重複
        if self.instance is None and Factory.objects.filter(pk=value).exists():
            raise serializers.ValidationError("這個工廠編號已經存在。")
        return value

    def create(self, validated_data):
        # remaining_carbon_quota 已經不用來顯示，但資料庫規定必填，所以填入年度額度
        return Factory.objects.create(
            remaining_carbon_quota=ANNUAL_CARBON_QUOTA, **validated_data
        )

    def _carbon(self, obj, field) -> float:
        # view 用 with_carbon_balance 查詢時已經算好；剛新增的工廠還沒有，才另外查一次
        if not hasattr(obj, field):
            obj = with_carbon_balance(Factory.objects.filter(pk=obj.pk)).get()
        return round(float(getattr(obj, field)), 2)

    def get_carbon_balance(self, obj) -> float:
        return self._carbon(obj, "carbon_balance")

    def get_carbon_emission(self, obj) -> float:
        return self._carbon(obj, "carbon_emission")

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


# 廠區頁面用：欄位名稱依前端 docs/api-contract.md 的 EmployeeRecordDto
class FactoryEmployeeSerializer(serializers.ModelSerializer):
    # 新增時可以不填，後端會自動產生編號（例如 P000000061）
    employee_id = serializers.CharField(source="employee_index", max_length=10, required=False)
    factory_id = serializers.CharField(read_only=True)
    job_title = serializers.CharField(source="title", max_length=20)
    telephone = serializers.CharField(source="phone", max_length=10)
    # 資料庫沒有這個欄位（組員決定先不新增），一律回傳 true
    is_company_employee = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = ["employee_id", "factory_id", "name", "job_title", "telephone", "is_company_employee"]

    def get_is_company_employee(self, obj) -> bool:
        return True

    def validate_employee_id(self, value):
        # 新增時才檢查：員工編號是主鍵，不能和現有的重複
        if self.instance is None and Employee.objects.filter(pk=value).exists():
            raise serializers.ValidationError("員工編號已存在。")
        return value

    def update(self, instance, validated_data):
        # 修改時不允許改員工編號（主鍵），有傳也忽略
        validated_data.pop("employee_index", None)
        return super().update(instance, validated_data)


class FactoryApiKeySerializer(serializers.ModelSerializer):
    uid = serializers.CharField(read_only=True)
    key = serializers.CharField(source="api_key", read_only=True)
    factory_id = serializers.CharField(source="factory.factory_index", read_only=True)
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = FactoryApiKey
        fields = [
            "uid",
            "name",
            "key",
            "factory_id",
            "created_by_name",
            "created_at",
        ]

    def get_created_by_name(self, obj) -> str:
        request = self.context.get("request")
        username = getattr(getattr(request, "user", None), "username", "")
        return username or obj.factory.factory_index