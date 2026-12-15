from django.urls import include, path
from .views import(
    AuthMeAPIView,
    AuthLoginAPIView,
    AuthRegisterAPIView,
    AuthLogoutAPIView,
)

urlpatterns = [
    path("auth/me", AuthMeAPIView.as_view(), name="auth-me"),
    path("auth/login", AuthLoginAPIView.as_view(), name="auth-login"),
    path("auth/register", AuthRegisterAPIView.as_view(), name="auth-register"),
    path("auth/logout", AuthLogoutAPIView.as_view(), name="auth-logout"),
]