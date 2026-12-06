from drf_spectacular.utils import OpenApiExample

FACTORY_EXAMPLES = [
    OpenApiExample(
        "Factory Example",
        value={
            "factory_index": "F001",
            "name": "台北一廠",
            "address": "台北市大安區忠孝東路一段1號",
            "purpose": "半導體製造",
            "remaining_carbon_quota": "5000.00",
        },
        request_only=True,
    )
]

SENSOR_EXAMPLES = [
    OpenApiExample(
        "Sensor Example",
        value={
            "sensor_index": "S001",
            "brand_model": "Siemens-CO2-X1",
            "data_range": "0-10000 ppm",
            "remark": "安裝於一號排氣口",
            "factory": "F001",
        },
        request_only=True,
    )
]

EMPLOYEE_EXAMPLES = [
    OpenApiExample(
        "Employee Example",
        value={
            "employee_index": "E001",
            "name": "王小明",
            "title": "廠務工程師",
            "phone": "0912345678",
            "factory": "F001",
        },
        request_only=True,
    )
]

SENSOR_DATA_EXAMPLES = [
    OpenApiExample(
        "SensorData Example",
        value={
            "data_index": "D001",
            "timestamp": "2026-12-06T10:00:00Z",
            "data_type": "CO2",
            "value": "415.2500",
            "sensor": "S001",
        },
        request_only=True,
    )
]

LOG_EXAMPLES = [
    OpenApiExample(
        "Log Example",
        value={
            "log_index": "L001",
            "timestamp": "2026-12-06T10:05:00Z",
            "content": "偵測到排氣口數值異常飆升",
            "sensor": "S001",
        },
        request_only=True,
    )
]

ERROR_EXAMPLES = [
    OpenApiExample(
        "Error Example",
        value={
            "error_index": "ERR001",
            "error_type": "排放超標",
            "description": "CO2 濃度超過警戒值",
            "event": "自動觸發警報",
            "is_handled": False,
        },
        request_only=True,
    )
]

DETECTION_EXAMPLES = [
    OpenApiExample(
        "Detection Example",
        value={
            "log": "L001",
            "error": "ERR001",
        },
        request_only=True,
    )
]

HANDLING_EXAMPLES = [
    OpenApiExample(
        "Handling Example",
        value={
            "error": "ERR001",
            "employee": "E001",
        },
        request_only=True,
    )
]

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