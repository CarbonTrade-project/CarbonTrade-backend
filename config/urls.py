from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path, re_path
from core.common.exceptions import custom_404_handler
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def home(request):
    return JsonResponse({"status": "ok", "message": "Backend API is running."})


urlpatterns = [
    path("", home),
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/", include("core.urls")),
    re_path(r"^api/.*$", custom_404_handler),
]

handler404 = "core.common.exceptions.custom_404_handler"
handler500 = "core.common.exceptions.custom_500_handler"