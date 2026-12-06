from django.db import transaction
from .models import CarbonTradingRecord, Factory


class BaseTableController:
    """通用資料表邏輯控制器：處理動態查詢參數過濾"""

    @staticmethod
    def filter_queryset(queryset, query_params):
        filters = query_params.dict()
        # 移除 DRF 分頁或控制用保留字，避免 ORM filter 報錯
        filters.pop("limit", None)
        filters.pop("page", None)
        if filters:
            return queryset.filter(**filters)
        return queryset


class CarbonTradeController(BaseTableController):
    """專屬碳交易的商業邏輯控制器（範例：交易時同步扣減工廠剩餘碳額度）"""

    @staticmethod
    @transaction.atomic
    def execute_trade(serializer):
        record = serializer.save()
        factory = record.factory
        # 假設交易為售出碳權，扣減該工廠剩餘碳額度
        factory.remaining_carbon_quota -= record.amount
        factory.save()
        return record