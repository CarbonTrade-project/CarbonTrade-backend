from django.urls import path

from .views import (
    CarbonTradingRecordDetailAPIView,
    CarbonTradingRecordListAPIView,
    ExchangeListAPIView,
    ExchangeDetailAPIView,
)

urlpatterns = [
    path("exchanges/", ExchangeListAPIView.as_view(), name="exchange-list"),
    path(
        "carbon_trading_records/",
        CarbonTradingRecordListAPIView.as_view(),
        name="carbon-trading-record-list",
    ),
    path("exchanges/<str:pk>", ExchangeDetailAPIView.as_view(), name="exchange-detail"),
    path(
        "carbon_trading_records/<str:pk>/",
        CarbonTradingRecordDetailAPIView.as_view(),
        name="carbon-trading-record-detail",
    ),
]
