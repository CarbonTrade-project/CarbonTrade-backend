from django.contrib.auth import authenticate
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, inline_serializer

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
            return Response(
                {"code": "UNAUTHORIZED", "message": "尚未登入或憑證已過期。", "details": {}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        if not request.user or not request.user.is_authenticated:
            return Response(
                {"code": "UNAUTHORIZED", "message": "尚未登入或憑證已過期。", "details": {}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        serializer = UpdateProfileSerializer(
            instance=request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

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
        )
    )
    def post(self, request):
        username = request.data.get("username", "")
        password = request.data.get("password", "")
        user = authenticate(request, username=username, password=password)
        if not user:
            return Response(
                {"code": "UNAUTHORIZED", "message": "帳號或密碼錯誤。", "details": {}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(_build_auth_payload(user), status=status.HTTP_200_OK)

@extend_schema(tags=["Auth"])
class AuthRegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_build_auth_payload(user), status=status.HTTP_201_CREATED)

@extend_schema(tags=["Auth"])
class AuthLogoutAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        response = Response({"detail": "Logged out"}, status=status.HTTP_200_OK)
        response.delete_cookie("access_token", path="/")
        return response
