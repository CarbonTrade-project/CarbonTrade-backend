import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import (
    CarbonTradingRecord,
    Detection,
    Employee,
    Error,
    Exchange,
    Factory,
    Handling,
    Log,
    Sensor,
    SensorData,
)

# 1. 建立資料表對照表（網址路徑名稱 -> 對應的 Model 類別）
MODEL_MAP = {
    "factorys": Factory,
    "sensors": Sensor,
    "employees": Employee,
    "sensor_datas": SensorData,
    "logs": Log,
    "errors": Error,
    "detection": Detection,
    "handling": Handling,
    "exchanges": Exchange,
    "carbon_trading_records": CarbonTradingRecord,
}


@csrf_exempt
def table_api(request, table_name):
    # 根據前端呼叫的網址，取出對應的 Model
    model = MODEL_MAP.get(table_name)
    if not model:
        return JsonResponse(
            {
                "error": f"找不到資料表 '{table_name}'",
                "available_tables": list(MODEL_MAP.keys()),
            },
            status=404,
        )

    # 3. GET：查詢資料（支援 ?欄位=值 的條件過濾，例如 ?factory_index=B000000001）
    if request.method == "GET":
        filters = request.GET.dict()
        try:
            # 預設最多回傳 500 筆，避免 sensor_datas 一萬多筆把前端網頁卡死
            limit = int(filters.pop("limit", 500))
            queryset = model.objects.filter(**filters).values()[:limit]
            return JsonResponse(
                {"table": table_name, "count": len(queryset), "data": list(queryset)}
            )
        except Exception as e:
            return JsonResponse({"error": f"查詢條件錯誤: {str(e)}"}, status=400)