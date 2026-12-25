from core.models import FactoryApiKey
from django.utils import timezone
from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_factory_owner(user, factory_id):
    """這個使用者是不是這間工廠的負責人"""
    if not user or not user.is_authenticated:
        return False
    # 負責人的工廠存在 users ↔ factorys 的多對多關聯（owned_factories）
    return (
        user.role == "owner"
        and user.owned_factories.filter(factory_index=factory_id).exists()
    )


class IsFactoryOwner(BasePermission):
    """
    所有動作（包含查詢）都只限「這間工廠的負責人」。
    例如搜尋可加入的員工帳號，只有負責人需要用到。
    """

    message = "只有這間工廠的負責人可以使用這個功能。"

    def has_permission(self, request, view):
        return is_factory_owner(request.user, view.kwargs.get("factory_id"))


class IsFactoryOwnerOrReadOnly(BasePermission):
    """
    廠區權限：查詢 (GET) 開放給所有人；新增、修改、刪除只限「這間工廠的負責人」。

    使用方式：在 View 加上 permission_classes = [IsFactoryOwnerOrReadOnly]，
    且網址要有 <factory_id>，例如 factories/<str:factory_id>/sensors。

    回傳結果：
      - 沒有登入        → 401 UNAUTHORIZED（前端會清除登入狀態）
      - 登入但不是負責人 → 403 FORBIDDEN（前端會顯示沒有權限）
    """

    message = "只有這間工廠的負責人可以新增、修改或刪除。"

    def has_permission(self, request, view):
        # GET、HEAD、OPTIONS 只讀取資料，不檢查權限
        if request.method in SAFE_METHODS:
            return True

        # 沒登入時回傳 False，DRF 會自動改回 401（因為使用者還沒驗證身分）
        return is_factory_owner(request.user, view.kwargs.get("factory_id"))


class HasValidFactoryApiKey(BasePermission):
    """檢查 Header 的 X-API-Key 是否合法，且（若有 factory_id）符合該廠房"""
    message = "無效或缺少 X-API-Key，或此 Key 無權存取該廠房。"

    def has_permission(self, request, view):
        api_key = request.headers.get("X-API-Key", "").strip()
        if not api_key:
            return False

        key_obj = (
            FactoryApiKey.objects.select_related("factory")
            .filter(api_key=api_key, is_active=True)
            .first()
        )
        if not key_obj:
            return False

        # 如果網址裡有帶 factory_id，確保 Key 綁定的工廠跟網址一致
        factory_id = view.kwargs.get("factory_id")
        if factory_id and str(key_obj.factory_id) != str(factory_id):
            return False

        # 把找到的工廠與 key 掛在 request 上，方便 View 直接拿來用
        request.api_key_obj = key_obj
        request.api_key_factory = key_obj.factory

        # 更新最後使用時間
        key_obj.last_used_at = timezone.now()
        key_obj.save(update_fields=["last_used_at"])
        return True