from django.urls import path

from .views import (
    CarbonTradingRecordDetailAPIView,
    CarbonTradingRecordListAPIView,
    ExchangeListAPIView,
)

urlpatterns = [
    # path("exchanges/", ExchangeListAPIView.as_view(), name="exchange-list"),
    # path(
    #     "carbon_trading_records/",
    #     CarbonTradingRecordListAPIView.as_view(),
    #     name="carbon-trading-record-list",
    # ),
    # path(
    #     "carbon_trading_records/<int:pk>/",
    #     CarbonTradingRecordDetailAPIView.as_view(),
    #     name="carbon-trading-record-detail",
    # ),
]
