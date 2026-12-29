import logging
from http import HTTPStatus
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

logger = logging.getLogger(__name__)

CUSTOM_MESSAGES = {
    "NotAuthenticated": "請先登入後再操作。",
    "AuthenticationFailed": "登入憑證無效或已過期，請重新登入。",
    "InvalidToken": "Token 無效或已過期，請重新登入。",
    "PermissionDenied": "你沒有權限執行此操作。",
    "MethodNotAllowed": "此端點不支援該請求方法。",
    "Throttled": "請求過於頻繁，請稍後再試。",
}


def _get_status_code_name(http_status: int) -> str:
    """直接用 Python 內建 HTTPStatus 取得標準名稱，涵蓋所有 2xx/3xx/4xx/5xx，不會漏掉"""
    try:
        return HTTPStatus(http_status).name
    except ValueError:
        return f"HTTP_{http_status}"


class ApiResponse:
    """全系統唯一的輸出入口：成功維持原始結構（相容前端），錯誤統一格式"""

    @staticmethod
    def ok(data=None, http_status=status.HTTP_200_OK):
        # 不包外殼，直接回傳前端預期的 JSON 結構
        return Response(data if data is not None else {}, status=http_status)

    @staticmethod
    def created(data=None):
        return ApiResponse.ok(data=data, http_status=status.HTTP_201_CREATED)

    @staticmethod
    def error(
        message: str = "請求失敗",
        code: str | None = None,
        details=None,
        http_status=status.HTTP_400_BAD_REQUEST,
        debug=None,
    ):
        payload = {
            "code": code or _get_status_code_name(http_status),
            "message": message,
            "details": details if details is not None else {},
        }
        if debug is not None:
            payload["debug"] = debug
        return Response(payload, status=http_status)


def _flatten_error_messages(data, prefix: str = "") -> list[str]:
    """將 DRF 巢狀錯誤結構（dict / list）攤平成可讀的錯誤訊息清單。"""
    messages: list[str] = []

    if isinstance(data, dict):
        for key, value in data.items():
            if key in ("detail", "non_field_errors"):
                next_prefix = prefix
            else:
                next_prefix = f"{prefix}.{key}" if prefix else str(key)
            messages.extend(_flatten_error_messages(value, next_prefix))
    elif isinstance(data, list):
        for item in data:
            messages.extend(_flatten_error_messages(item, prefix))
    else:
        text = str(data).strip()
        if text:
            messages.append(f"{prefix}: {text}" if prefix else text)

    return messages


def _request_meta(context) -> dict:
    request = context.get("request") if isinstance(context, dict) else None
    if request is None:
        return {}
    return {
        "method": getattr(request, "method", ""),
        "path": getattr(request, "path", ""),
    }


def custom_exception_handler(exc, context):
    # 1. 處理 DRF 已知的錯誤（400 / 401 / 403 / 404 / 405）
    response = exception_handler(exc, context)
    if response is not None:
        exc_name = type(exc).__name__
        flattened = _flatten_error_messages(response.data)

        if exc_name in CUSTOM_MESSAGES:
            message = CUSTOM_MESSAGES[exc_name]
        else:
            message = "；".join(flattened) if flattened else "請求失敗，請稍後再試。"

        details = response.data if isinstance(response.data, dict) else {"errors": response.data}
        debug = (
            {
                "exception": exc_name,
                **_request_meta(context),
            }
            if settings.DEBUG
            else None
        )

        return ApiResponse.error(
            message=message,
            details=details,
            http_status=response.status_code,
            debug=debug,
        )

    # 2. 處理未預期的伺服器例外（500）：完整 Traceback 印在後端終端機
    logger.exception("Unhandled API exception: %s", exc)

    debug = (
        {
            "exception": type(exc).__name__,
            "error": str(exc),
            **_request_meta(context),
        }
        if settings.DEBUG
        else None
    )

    return ApiResponse.error(
        message="伺服器處理請求時發生錯誤，請稍後再試。",
        http_status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        debug=debug,
    )


@csrf_exempt
def custom_404_handler(request, exception=None):
    payload = {
        "code": "NOT_FOUND",
        "message": f"找不到 API 路徑",
        "details": {},
    }
    if settings.DEBUG:
        payload["debug"] = {
            "exception": "Resolver404",
            "method": request.method,
            "path": request.path,
        }
    return JsonResponse(payload, status=404)


def custom_500_handler(request):
    payload = {
        "code": "INTERNAL_SERVER_ERROR",
        "message": "伺服器處理請求時發生錯誤，請稍後再試。",
        "details": {},
    }
    if settings.DEBUG:
        payload["debug"] = {
            "exception": "ServerError",
            "method": request.method,
            "path": request.path,
        }
    return JsonResponse(payload, status=500)