from django.urls import include, path

urlpatterns = [
    path("", include("core.routers.facility.urls")),
    path("", include("core.routers.incident.urls")),
    path("", include("core.routers.monitoring.urls")),
    path("", include("core.routers.trading.urls")),
    path("", include("core.routers.auth.urls")),
]
