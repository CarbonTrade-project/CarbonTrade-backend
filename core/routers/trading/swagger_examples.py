from drf_spectacular.utils import OpenApiExample

EXCHANGE_EXAMPLES = [
    OpenApiExample(
        "Exchange Example (TCX)",
        value={
            "name": "臺灣碳權交易所（TCX）",
            "country": "臺灣",
            "currency": "TWD",
        },
        request_only=True,
    ),
    OpenApiExample(
        "Exchange Example (Xpansiv)",
        value={
            "name": "Xpansiv",
            "country": "美國",
            "currency": "USD",
        },
        request_only=True,
    ),
]

CARBON_TRADING_RECORD_EXAMPLES = [
    OpenApiExample(
        "CarbonTradingRecord Example (Xpansiv)",
        value={
            "record_index": "T000000001",
            "traded_at": "2026-09-02T23:15:00Z",
            "amount": 52,
            "unit_price": "19.89",
            "is_paid": True,
            "exchange": "Xpansiv",
            "factory": "B000000008",
        },
        request_only=True,
    ),
    OpenApiExample(
        "CarbonTradingRecord Example (TCX)",
        value={
            "record_index": "T000000002",
            "traded_at": "2026-09-03T13:15:00Z",
            "amount": 48,
            "unit_price": "3257.00",
            "is_paid": True,
            "exchange": "臺灣碳權交易所（TCX）",
            "factory": "B000000007",
        },
        request_only=True,
    ),
]
