from drf_spectacular.utils import OpenApiExample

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
