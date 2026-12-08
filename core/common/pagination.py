from drf_spectacular.utils import OpenApiParameter

# @extend_schema搭配PAGINATION_PARAMS可以自訂參數
PAGINATION_PARAMS = [
    OpenApiParameter(name="page", type=int, default=1, description="頁碼"),
    OpenApiParameter(name="limit", type=int, default=50, description="每頁筆數"),
]

# 統一資料分頁邏輯
def paginate_queryset(queryset, query_params):
    try:
        page = max(int(query_params.get("page", 1)), 1)
        limit = min(max(int(query_params.get("limit", 50)), 1), 200) # 最高只能撈200筆
    except ValueError:
        page, limit = 1, 50
    start = (page - 1) * limit
    return queryset[start : start + limit]
