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
    response = exception_handler(exc, context)
    if response is not None:
        code = STATUS_CODE_MAP.get(response.status_code, "SERVER_ERROR")
        flattened = _flatten_error_messages(response.data)
        message = "；".join(flattened) if flattened else "Request failed."

        details = response.data if isinstance(response.data, dict) else {"errors": response.data}
        payload = {
            "code": code,
            "message": message,
            "details": details,
        }
        if settings.DEBUG:
            payload["debug"] = {
                "exception": type(exc).__name__,
                **_request_meta(context),
            }

        response.data = payload
        return response

    # 未預期的伺服器例外：完整 Traceback 印在後端終端機
    logger.exception("Unhandled API exception: %s", exc)

    if settings.DEBUG:
        return Response(
            {
                "code": "SERVER_ERROR",
                "message": f"{type(exc).__name__}: {exc}",
                "details": {
                    "exception": type(exc).__name__,
                    "error": str(exc),
                    **_request_meta(context),
                },
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(
        {
            "code": "SERVER_ERROR",
            "message": "伺服器處理請求時發生錯誤，請稍後再試。",
            "details": {},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
