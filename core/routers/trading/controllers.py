from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from core.common.carbon import with_carbon_balance
from core.common.controllers import BaseTableController
from core.common.permissions import is_factory_owner
from core.models import CarbonTradingRecord, Factory


class CarbonTradeController(BaseTableController):
    """專屬碳交易的商業邏輯控制器"""

    # 交易一律視為售出碳權。碳餘額在查詢時會減掉所有交易（見 core/common/carbon.py），
    # 所以這裡只要檢查並存交易紀錄，不用再扣一次餘額

    @transaction.atomic
    def execute_trade(self, serializer, user):
        """新增交易：只限工廠負責人，而且不能賣超過碳餘額"""
        factory_id = serializer.validated_data["factory"].pk
        self._check_owner(user, factory_id)
        self._lock_factory(factory_id)
        self._check_balance(factory_id, serializer.validated_data["amount"])
        return serializer.save()

    @transaction.atomic
    def update_trade(self, serializer, user):
        """修改交易：增加數量時，多賣的部分不能超過碳餘額"""
        factory_id = serializer.instance.factory_id
        self._check_owner(user, factory_id)
        self._lock_factory(factory_id)
        # 鎖定後才讀原本的數量，避免拿到別人剛改過之前的舊數字
        old_amount = CarbonTradingRecord.objects.values_list("amount", flat=True).get(
            pk=serializer.instance.pk
        )
        extra = serializer.validated_data.get("amount", old_amount) - old_amount
        # 減少數量、或只改收款狀態時不用檢查餘額
        if extra > 0:
            self._check_balance(factory_id, extra)
        return serializer.save()

    def _check_owner(self, user, factory_id):
        if not is_factory_owner(user, factory_id):
            raise PermissionDenied("只有這間工廠的負責人可以新增或修改碳交易。")

    def _lock_factory(self, factory_id):
        # SELECT ... FOR UPDATE：同一間工廠的交易要排隊，等前一筆存完才輪到下一筆
        # 必須先鎖定、再用另一次查詢算餘額，才會算到前一筆剛存好的交易
        Factory.objects.select_for_update().only("pk").get(pk=factory_id)

    def _check_balance(self, factory_id, amount):
        balance = with_carbon_balance(Factory.objects.filter(pk=factory_id)).get().carbon_balance
        if amount > balance:
            raise ValidationError(
                {"amount": f"碳餘額不足：目前剩 {balance:.2f} 噸，無法再賣出 {amount} 噸。"}
            )
