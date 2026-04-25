from typing import Optional
from fastapi import APIRouter, Query, Request

from app.core import (
    success_response,
    limiter
)
from app.services import captcha_service

router = APIRouter(prefix="/captcha", tags=["图形验证码"])


@router.get("/generate")
@limiter.limit("30/minute")
def generate_captcha(
    request: Request,
    purpose: Optional[str] = Query("login", description="验证码用途: login/register/admin"),
):
    captcha_id, image_data = captcha_service.create_captcha(purpose)
    return success_response(
        data={
            "captcha_id": captcha_id,
            "image_data": image_data
        },
        message="验证码生成成功"
    )


@router.get("/refresh")
@limiter.limit("30/minute")
def refresh_captcha(
    request: Request,
    purpose: Optional[str] = Query("login", description="验证码用途"),
):
    return generate_captcha(request, purpose)
