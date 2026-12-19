from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer, UserSerializer
from rest_framework.permissions import AllowAny

def _set_auth_cookie(response: Response, user) -> Response:
    refresh = RefreshToken.for_user(user)
    response.set_cookie(
        key="access_token",
        value=str(refresh.access_token),
        httponly=True,
        secure=not settings.DEBUG,  # 正式環境 HTTPS 為 True；本機開發 False 瀏覽器才會寫入
        samesite="Lax",
        path="/",
    )
    return response


class AuthMeAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        if not request.user or not request.user.is_authenticated:
            return Response(
                {"code": "UNAUTHORIZED", "message": "尚未登入或憑證已過期。", "details": {}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(UserSerializer(request.user).data)


class AuthLoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username", "")
        password = request.data.get("password", "")
        user = authenticate(request, username=username, password=password)
        if not user:
            return Response(
                {"code": "UNAUTHORIZED", "message": "帳號或密碼錯誤。", "details": {}},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        response = Response(UserSerializer(user).data, status=status.HTTP_200_OK)
        return _set_auth_cookie(response, user)


class AuthRegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        response = Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return _set_auth_cookie(response, user)


class AuthLogoutAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        response = Response({"detail": "Logged out"}, status=status.HTTP_200_OK)
        response.delete_cookie("access_token", path="/")
        return response