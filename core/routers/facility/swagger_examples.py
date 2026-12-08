from drf_spectacular.utils import OpenApiExample

FACTORY_EXAMPLES = [
    OpenApiExample(
        "Factory Example",
        value={
            "factory_index": "B000000001",
            "name": "晶昇半導體廠",
            "address": "新竹市東區光復路12號",
            "purpose": "半導體晶圓製造",
            "remaining_carbon_quota": "11129.98",
        },
        request_only=True,
    )
]

EMPLOYEE_EXAMPLES = [
    OpenApiExample(
        "Employee Example",
        value={
            "employee_index": "P000000001",
            "name": "Grace",
            "title": "廠長",
            "phone": "0971868457",
            "factory": "B000000001",
        },
        request_only=True,
    )
]
