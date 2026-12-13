from rest_framework.views import exception_handler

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
        detail = response.data.get("detail", "Request failed.") if isinstance(response.data, dict) else str(response.data)
        response.data = {
            "code": code,
            "message": str(detail),
            "details": response.data if isinstance(response.data, dict) else {},
        }
    return response