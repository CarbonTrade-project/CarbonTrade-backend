import logging
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)

STATUS_CODE_MAP = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
}


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        code = STATUS_CODE_MAP.get(response.status_code, "SERVER_ERROR")
        detail = (
            response.data.get("detail", "Request failed.")
            if isinstance(response.data, dict)
            else str(response.data)
        )
        response.data = {
            "code": code,
            "message": str(detail),
            "details": response.data if isinstance(response.data, dict) else {},
        }
        return response

    # 未預期的伺服器例外：詳細 Traceback 只印在後端終端機
    logger.exception("Unhandled API exception: %s", exc)

    # 回傳給前端的永遠是符合你契約格式的乾淨 JSON
    return Response(
        {
            "code": "SERVER_ERROR",
            "message": "伺服器處理請求時發生錯誤，請稍後再試。",
            "details": {},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )