from drf_spectacular.utils import OpenApiExample

EXCHANGE_EXAMPLES = [
    OpenApiExample(
        "Exchange Example",
        value={
            "name": "Taiwan Carbon Exchange",
            "country": "Taiwan",
            "currency": "TWD",
        },
        request_only=True,
    )
]

CARBON_TRADING_RECORD_EXAMPLES = [
    OpenApiExample(
        "CarbonTradingRecord Example",
        value={
            "record_index": "TR001",
            "traded_at": "2026-12-06T11:00:00Z",
            "amount": 100,
            "unit_price": "850.00",
            "is_paid": True,
            "exchange": "Taiwan Carbon Exchange",
            "factory": "F001",
        },
        request_only=True,
    )
]
