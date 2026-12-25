"""
碳餘額計算（查詢時即時計算，不存進資料庫）

    碳餘額 = 年度額度 − 感測器量到的碳排 − 已賣出的碳權      （單位都是公噸）
    碳排   = 饋線電錶功率 (kW) × 0.5 小時 × 排碳係數 (kg/度) ÷ 1000
"""
from decimal import Decimal

from django.db.models import DecimalField, ExpressionWrapper, F, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce

from core.models import CarbonTradingRecord, SensorData

# 每間工廠的年度碳額度（公噸），暫定每間相同
ANNUAL_CARBON_QUOTA = Decimal("25000")

# 電力排碳係數（公斤 CO2e / 度）：113 年度
EMISSION_FACTOR = Decimal("0.474")

# 感測器每 30 分鐘記錄一筆功率，所以一筆 = 功率 × 0.5 小時
HOURS_PER_RECORD = Decimal("0.5")

# 只算饋線電錶。建築分項電錶量的用電已經包含在饋線裡，再加會重複計算
FEEDER_DATA_TYPE = "Historical Electricity Load (kW)"

# 一筆功率 (kW) 要乘多少才會變成碳排（公噸）
TONS_PER_KW_RECORD = HOURS_PER_RECORD * EMISSION_FACTOR / 1000

TONS = DecimalField(max_digits=20, decimal_places=6)


def with_carbon_balance(factories):
    """
    幫每間工廠加上三個計算出來的欄位（公噸）：
      carbon_emission：感測器量到的碳排
      carbon_sold    ：已賣出的碳權（未收款的交易也算）
      carbon_balance ：碳餘額

    碳排和交易分成兩個子查詢各自加總。如果直接 JOIN 兩張表再 SUM，
    每筆感測器資料會和每筆交易互相配對，數字會變成好幾倍。
    """
    emission = (
        SensorData.objects.filter(
            sensor__factory=OuterRef("pk"), data_type=FEEDER_DATA_TYPE
        )
        .values("sensor__factory")  # 等於 GROUP BY 工廠
        .annotate(total=Sum("value") * Value(TONS_PER_KW_RECORD, output_field=TONS))
        .values("total")
    )
    sold = (
        CarbonTradingRecord.objects.filter(factory=OuterRef("pk"))
        .values("factory")
        .annotate(total=Sum("amount"))
        .values("total")
    )
    zero = Value(Decimal("0"), output_field=TONS)
    return factories.annotate(
        # Coalesce：沒有資料時 SUM 是 NULL，改成 0
        carbon_emission=Coalesce(Subquery(emission, output_field=TONS), zero),
        carbon_sold=Coalesce(Subquery(sold, output_field=TONS), zero),
    ).annotate(
        carbon_balance=ExpressionWrapper(
            Value(ANNUAL_CARBON_QUOTA, output_field=TONS)
            - F("carbon_emission")
            - F("carbon_sold"),
            output_field=TONS,
        ),
    )
