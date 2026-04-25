import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator, model_validator


TEMP_EMAIL_SUFFIX = "@temp.furryhome.com"


def validate_phone(v: str) -> str:
    if v and not re.match(r"^1[3-9]\d{9}$", v):
        raise ValueError("请输入正确的11位手机号码")
    return v


class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    nickname: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=20)
    province: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    district: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = Field(None, max_length=255)
    tagline: Optional[str] = Field(None, max_length=100)


class UserLogin(BaseModel):
    username: str
    password: str


class CaptchaLogin(BaseModel):
    username: str
    password: str
    captcha_id: str
    captcha_code: str


class PhoneRegister(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    phone: str = Field(..., min_length=11, max_length=11)
    verify_code: str = Field(..., min_length=6, max_length=6)
    password: str = Field(..., min_length=6, max_length=100)
    email: Optional[EmailStr] = None
    nickname: Optional[str] = Field(None, max_length=50)
    captcha_id: Optional[str] = None
    captcha_code: Optional[str] = None
    
    _validate_phone = validator("phone", allow_reuse=True)(validate_phone)


class SendCodeRequest(BaseModel):
    phone: str = Field(..., min_length=11, max_length=11)
    purpose: str = Field(default="register", description="用途: register 注册, reset 重置密码")
    
    _validate_phone = validator("phone", allow_reuse=True)(validate_phone)


class ResetPasswordRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    phone: str = Field(..., min_length=11, max_length=11)
    verify_code: str = Field(..., min_length=6, max_length=6)
    new_password: str = Field(..., min_length=6, max_length=100)
    
    _validate_phone = validator("phone", allow_reuse=True)(validate_phone)


class ChangePhoneRequest(BaseModel):
    new_phone: str = Field(..., min_length=11, max_length=11)
    verify_code: str = Field(..., min_length=6, max_length=6)
    
    _validate_phone = validator("new_phone", allow_reuse=True)(validate_phone)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100)


class UserUpdate(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    province: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    district: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = Field(None, max_length=255)
    tagline: Optional[str] = Field(None, max_length=100)


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime
    email: Optional[str] = None

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def filter_temp_email(cls, data):
        if hasattr(data, 'email'):
            email = data.email
        elif isinstance(data, dict):
            email = data.get('email')
        else:
            email = None
        
        if email and isinstance(email, str) and email.endswith(TEMP_EMAIL_SUFFIX):
            if hasattr(data, 'email'):
                data.email = None
            elif isinstance(data, dict):
                data['email'] = None
        return data


class UserPublic(BaseModel):
    id: int
    username: str
    nickname: Optional[str]
    avatar_url: Optional[str]

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: Optional[int] = None
