class BaseTableController:
    """通用資料表邏輯控制器：處理動態查詢參數過濾"""

    def filter_queryset(self, queryset, query_params):
        # 建立全新字典副本
        filters = query_params.dict()
        # 移除 DRF 分頁或控制用保留字，避免 ORM filter 報錯
        filters.pop("limit", None)
        filters.pop("page", None)
        # q 是關鍵字搜尋，由 search_queryset 處理，不是資料表欄位
        filters.pop("q", None)
        if filters:
            return queryset.filter(**filters)
        return queryset
