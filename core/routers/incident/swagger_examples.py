from drf_spectacular.utils import OpenApiExample

ERROR_EXAMPLES = [
    OpenApiExample(
        "Error Example",
        value={
            "error_index": "E000000001",
            "error_type": "資料範圍",
            "description": "Voltage Level大於250",
            "event": "電容器組投入造成電壓突升",
            "is_handled": True,
        },
        request_only=True,
    )
]

DETECTION_EXAMPLES = [
    OpenApiExample(
        "Detection Example",
        value={
            "log": "L000000177",
            "error": "E000000001",
        },
        request_only=True,
    )
]

HANDLING_EXAMPLES = [
    OpenApiExample(
        "Handling Example",
        value={
            "error": "E000000001",
            "employee": "P000000032",
        },
        request_only=True,
    )
]
