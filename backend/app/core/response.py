from datetime import datetime
from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationInfo(BaseModel):
    total: int = Field(..., description="总条数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页条数")
    total_pages: int = Field(..., description="总页数")


class ApiResponse(BaseModel, Generic[T]):
    success: bool = Field(default=True, description="是否成功")
    code: int = Field(default=200, description="状态码")
    message: str = Field(default="操作成功", description="消息")
    data: Optional[T] = Field(default=None, description="数据")
    pagination: Optional[PaginationInfo] = Field(default=None, description="分页信息")
    error_code: Optional[str] = Field(default=None, description="错误码")
    timestamp: int = Field(default_factory=lambda: int(datetime.now().timestamp()))

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "code": 200,
                    "message": "获取成功",
                    "data": {"id": 1, "name": "test"},
                    "timestamp": 1713512345
                }
            ]
        }
    }


def success_response(
    data: Any = None,
    message: str = "操作成功",
    status_code: int = 200,
    pagination: Optional[PaginationInfo] = None
) -> ApiResponse:
    return ApiResponse(
        success=True,
        code=status_code,
        message=message,
        data=data,
        pagination=pagination
    )


def error_response(
    message: str = "操作失败",
    status_code: int = 400,
    error_code: str = "ERROR"
) -> ApiResponse:
    return ApiResponse(
        success=False,
        code=status_code,
        message=message,
        error_code=error_code
    )


def pagination_response(
    data: List[Any],
    total: int,
    page: int,
    page_size: int,
    message: str = "获取成功"
) -> ApiResponse:
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    pagination = PaginationInfo(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
    return ApiResponse(
        success=True,
        code=200,
        message=message,
        data=data,
        pagination=pagination
    )
