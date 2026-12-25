from django.contrib.auth import authenticate
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, inline_serializer, OpenApiExample

from core.common.exceptions import ApiResponse
from .serializers import (
    RegisterSerializer,
    UpdateProfileSerializer,
    UserSerializer,
)


def _build_auth_payload(user) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        **UserSerializer(user).data,
        "access_token": str(refresh.access_token),
    }


@extend_schema(tags=["Auth"])
class AuthMeAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        if not request.user or not request.user.is_authenticated:
            return ApiResponse.error(
                message="尚未登入或憑證已過期。",
                http_status=status.HTTP_401_UNAUTHORIZED,
            )
        return ApiResponse.ok(UserSerializer(request.user).data)

    def patch(self, request):
        if not request.user or not request.user.is_authenticated:
            return ApiResponse.error(
                message="尚未登入或憑證已過期。",
                http_status=status.HTTP_401_UNAUTHORIZED,
            )
        serializer = UpdateProfileSerializer(
            instance=request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return ApiResponse.ok(UserSerializer(user).data)


@extend_schema(tags=["Auth"])
class AuthLoginAPIView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=inline_serializer(
            name="LoginRequest",
            fields={
                "username": serializers.CharField(),
                "password": serializers.CharField(),
            },
        ),
        examples=[
            OpenApiExample(
                name="預設登入範例",
                summary="一般使用者登入",
                value={
                    "username": "yein87u",
                    "password": "123456789a",
                },
                request_only=True,
            ),
        ],
    )
    def post(self, request):
        username = request.data.get("username", "")
        password = request.data.get("password", "")
        user = authenticate(request, username=username, password=password)
        if not user:
            return ApiResponse.error(
                message="帳號或密碼錯誤。",
                http_status=status.HTTP_401_UNAUTHORIZED,
            )
        return ApiResponse.ok(_build_auth_payload(user))


@extend_schema(tags=["Auth"])
class AuthRegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return ApiResponse.created(_build_auth_payload(user))


@extend_schema(tags=["Auth"])
class AuthLogoutAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        response = ApiResponse.ok({"detail": "Logged out"})
        response.delete_cookie("access_token", path="/")
        return response