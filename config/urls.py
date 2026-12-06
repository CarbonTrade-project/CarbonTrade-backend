from core.views import table_api  # 1. 改成匯入新的 table_api
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path


def home(request):
    return JsonResponse({"status": "ok", "message": "Backend API is running."})


urlpatterns = [
    path("", home),
    path("admin/", admin.site.urls),
    path(
        "api/<str:table_name>/", table_api
    ),  # 2. 用 <str:table_name> 動態對應所有 10 張資料表
]