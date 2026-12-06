from dependency_injector import containers, providers

from core.common.controllers import BaseTableController
from core.routers.trading.controllers import CarbonTradeController


class Container(containers.DeclarativeContainer):
    """集中管理與注入各 Controller 依賴的 DI 容器"""

    wiring_config = containers.WiringConfiguration(packages=["core.routers"])

    base_controller = providers.Factory(BaseTableController)
    carbon_trade_controller = providers.Factory(CarbonTradeController)
