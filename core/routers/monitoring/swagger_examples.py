from drf_spectacular.utils import OpenApiExample

SENSOR_EXAMPLES = [
    OpenApiExample(
        "Sensor Example",
        value={
            "sensor_index": "S000000001",
            "brand_model": "Schneider PowerLogic PM5560",
            "data_range": "負載 5–2583 kW；電壓 208–252 V；電流 0.02–11.04(資料中電流=負載÷電壓，實質為 kA 尺度)；PF 0.18–1.0；頻率 49.18–50.80 Hz",
            "remark": "饋線電力品質電錶－161kV 主變電站饋線",
            "factory": "B000000001",
        },
        request_only=True,
    )
]

SENSOR_DATA_EXAMPLES = [
    OpenApiExample(
        "SensorData Example",
        value={
            "data_index": "D000000001",
            "timestamp": "2026-11-01T00:00:00Z",
            "data_type": "Historical Electricity Load (kW)",
            "value": "2112.8700",
            "sensor": "S000000001",
        },
    )
]

LOG_EXAMPLES = [
    OpenApiExample(
        "Log Example",
        value={
            "log_index": "L000000001",
            "timestamp": "2026-11-01T02:00:00Z",
            "content": "Historical Electricity Load (kW):2103.81,Voltage Level (V):222.13,Current Level (A):9.471,Power Factor:0.954",
            "sensor": "S000000001",
        },
    )
]
