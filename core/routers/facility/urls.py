from django.urls import path

from .views import (
    AvailableEmployeeAPIView,
    EmployeeDetailAPIView,
    EmployeeListAPIView,
    FactoryDetailAPIView,
    FactoryEmployeeDetailAPIView,
    FactoryEmployeeListAPIView,
    FactoryListAPIView,
    FactorySaleListAPIView,
)

urlpatterns = [
    path("factories", FactoryListAPIView.as_view(), name="factory-list"),
    path("factories/<str:pk>", FactoryDetailAPIView.as_view(), name="factory-detail"),
    path("factories/<str:factory_id>/sales", FactorySaleListAPIView.as_view(), name="factory-sales"),
    path("factories/<str:factory_id>/employees", FactoryEmployeeListAPIView.as_view(), name="factory-employee-list"),
    path("factories/<str:factory_id>/employees/<str:employee_id>", FactoryEmployeeDetailAPIView.as_view(), name="factory-employee-detail"),
    path("factories/<str:factory_id>/available-employees", AvailableEmployeeAPIView.as_view(), name="factory-available-employees"),
    path("employees/", EmployeeListAPIView.as_view(), name="employee-list"),
    path("employees/<str:pk>/", EmployeeDetailAPIView.as_view(), name="employee-detail"),
]
