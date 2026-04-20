class AppException(Exception):
    def __init__(
        self,
        message: str = "操作失败",
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR"
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "资源不存在"):
        super().__init__(
            message=message,
            status_code=404,
            error_code="NOT_FOUND"
        )


class ForbiddenException(AppException):
    def __init__(self, message: str = "权限不足"):
        super().__init__(
            message=message,
            status_code=403,
            error_code="FORBIDDEN"
        )


class UnauthorizedException(AppException):
    def __init__(self, message: str = "未授权访问"):
        super().__init__(
            message=message,
            status_code=401,
            error_code="UNAUTHORIZED"
        )


class ValidationException(AppException):
    def __init__(self, message: str = "数据验证失败"):
        super().__init__(
            message=message,
            status_code=422,
            error_code="VALIDATION_ERROR"
        )


class BadRequestException(AppException):
    def __init__(self, message: str = "请求参数错误"):
        super().__init__(
            message=message,
            status_code=400,
            error_code="BAD_REQUEST"
        )


class ConflictException(AppException):
    def __init__(self, message: str = "资源冲突"):
        super().__init__(
            message=message,
            status_code=409,
            error_code="CONFLICT"
        )


class ServiceUnavailableException(AppException):
    def __init__(self, message: str = "服务暂时不可用"):
        super().__init__(
            message=message,
            status_code=503,
            error_code="SERVICE_UNAVAILABLE"
        )
