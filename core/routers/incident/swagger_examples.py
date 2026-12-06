from drf_spectacular.utils import OpenApiExample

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
