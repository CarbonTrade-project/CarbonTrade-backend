from rest_framework.permissions import SAFE_METHODS, BasePermission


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

        user = request.user
        # 沒登入時回傳 False，DRF 會自動改回 401（因為使用者還沒驗證身分）
        if not user or not user.is_authenticated:
            return False

        factory_id = view.kwargs.get("factory_id")
        # 負責人的工廠存在 users ↔ factorys 的多對多關聯（owned_factories）
        return (
            user.role == "owner"
            and user.owned_factories.filter(factory_index=factory_id).exists()
        )
