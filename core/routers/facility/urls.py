from django.urls import path

from .views import (
    EmployeeDetailAPIView,
    EmployeeListAPIView,
    FactoryDetailAPIView,
    FactoryListAPIView,
)

urlpatterns = [
    path("factorys/", FactoryListAPIView.as_view(), name="factory-list"),
    path("factorys/<str:pk>/", FactoryDetailAPIView.as_view(), name="factory-detail"),
    # path("employees/", EmployeeListAPIView.as_view(), name="employee-list"),
    # path(
    #     "employees/<str:pk>/", EmployeeDetailAPIView.as_view(), name="employee-detail"
    # ),
]
