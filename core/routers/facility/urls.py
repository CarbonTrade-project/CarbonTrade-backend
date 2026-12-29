from django.urls import path

from .views import (
    AvailableEmployeeAPIView,
    FactoryDetailAPIView,
    FactoryEmployeeDetailAPIView,
    FactoryEmployeeListAPIView,
    FactoryListAPIView,
    FactorySaleListAPIView,
    FactoryApiKeyAPIView,
    FactoryApiKeyDetailAPIView,
)

urlpatterns = [
    path("factories", FactoryListAPIView.as_view(), name="factory-list"),
    path("factories/<str:factory_id>", FactoryDetailAPIView.as_view(), name="factory-detail"),
    path("factories/<str:factory_id>/sales", FactorySaleListAPIView.as_view(), name="factory-sales"),
    path("factories/<str:factory_id>/employees", FactoryEmployeeListAPIView.as_view(), name="factory-employee-list"),
    path("factories/<str:factory_id>/employees/<str:employee_id>", FactoryEmployeeDetailAPIView.as_view(), name="factory-employee-detail"),
    path("factories/<str:factory_id>/available-employees", AvailableEmployeeAPIView.as_view(), name="factory-available-employees"),
    path("factories/<str:factory_id>/api-keys", FactoryApiKeyAPIView.as_view(), name="factory-api-key"),
    path("factories/<str:factory_id>/api-keys/<str:uid>", FactoryApiKeyDetailAPIView.as_view(), name="factory-api-key-detail",),
]
