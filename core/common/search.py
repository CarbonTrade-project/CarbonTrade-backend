from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter

# @extend_schema 搭配 SEARCH_PARAM，讓 Swagger 顯示搜尋欄位
SEARCH_PARAM = OpenApiParameter(name="q", type=str, description="關鍵字搜尋")


def search_queryset(queryset, query_params, fields):
    """
    關鍵字搜尋：處理網址的 ?q=文字，任何一個欄位包含這段文字就符合（不分大小寫）。
    沒有傳 q 或 q 是空白時，不做篩選。

    用法：search_queryset(sensors, request.query_params, ["sensor_index", "remark"])
    """
    q = query_params.get("q", "").strip()
    if not q:
        return queryset

    condition = Q()
    for field in fields:
        # |= 是「或」：等於 SQL 的 WHERE a ILIKE '%q%' OR b ILIKE '%q%'
        condition |= Q(**{f"{field}__icontains": q})
    return queryset.filter(condition)
