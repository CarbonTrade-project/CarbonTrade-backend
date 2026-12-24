import logging
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)

STATUS_CODE_MAP = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "UNPROCESSABLE_ENTITY",
    429: "TOO_MANY_REQUESTS",
}

CUSTOM_MESSAGES = {
    "NotAuthenticated": "請先登入後再操作。",
    "AuthenticationFailed": "登入憑證無效或已過期，請重新登入。",
    "InvalidToken": "Token 無效或已過期，請重新登入。",
    "PermissionDenied": "你沒有權限執行此操作。",
    "MethodNotAllowed": "此端點不支援該請求方法。",
    "Throttled": "請求過於頻繁，請稍後再試。",
}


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
        code = STATUS_CODE_MAP.get(response.status_code, "SERVER_ERROR")
        exc_name = type(exc).__name__
        flattened = _flatten_error_messages(response.data)

        if exc_name in CUSTOM_MESSAGES:
            message = CUSTOM_MESSAGES[exc_name]
        else:
            message = "；".join(flattened) if flattened else "請求失敗，請稍後再試。"

        details = response.data if isinstance(response.data, dict) else {"errors": response.data}
        payload = {
            "code": code,
            "message": message,
            "details": details,
        }
        if settings.DEBUG:
            payload["debug"] = {
                "exception": exc_name,
                **_request_meta(context),
            }

        response.data = payload
        return response

    # 2. 處理未預期的伺服器例外（500）：完整 Traceback 印在後端終端機
    logger.exception("Unhandled API exception: %s", exc)

    payload = {
        "code": "SERVER_ERROR",
        "message": "伺服器處理請求時發生錯誤，請稍後再試。",
        "details": {},
    }
    if settings.DEBUG:
        payload["debug"] = {
            "exception": type(exc).__name__,
            "error": str(exc),
            **_request_meta(context),
        }

    return Response(payload, status=status.HTTP_500_INTERNAL_SERVER_ERROR)