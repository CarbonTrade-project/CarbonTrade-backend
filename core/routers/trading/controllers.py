from django.db import transaction

from core.common.controllers import BaseTableController


class CarbonTradeController(BaseTableController):
    """專屬碳交易的商業邏輯控制器（範例：交易時同步扣減工廠剩餘碳額度）"""

    @transaction.atomic
    def execute_trade(self, serializer):
        record = serializer.save()
        factory = record.factory
        # 假設交易為售出碳權，扣減該工廠剩餘碳額度
        factory.remaining_carbon_quota -= record.amount
        factory.save()
        return record
