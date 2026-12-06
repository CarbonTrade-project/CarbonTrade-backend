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
