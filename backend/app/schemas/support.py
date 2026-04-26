from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class SessionStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    CLOSED = "closed"


class SenderType(str, Enum):
    USER = "user"
    ADMIN = "admin"


class SupportMessageCreate(BaseModel):
    session_id: int = Field(..., ge=1)
    content: str = Field(..., min_length=1, max_length=2000)


class SupportSessionCreate(BaseModel):
    subject: Optional[str] = Field(None, max_length=200)


class SupportMessagePublic(BaseModel):
    id: int
    session_id: int
    sender_type: SenderType
    sender_id: int
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class SupportSessionPublic(BaseModel):
    id: int
    user_id: int
    admin_id: Optional[int] = None
    status: SessionStatus
    subject: Optional[str] = None
    last_message_at: datetime
    created_at: datetime
    updated_at: datetime
    
    user_nickname: Optional[str] = None
    user_avatar_url: Optional[str] = None
    admin_nickname: Optional[str] = None
    admin_avatar_url: Optional[str] = None
    unread_count: int = 0
    last_message: Optional[str] = None

    class Config:
        from_attributes = True


class SupportSessionDetail(BaseModel):
    session: SupportSessionPublic
    messages: list[SupportMessagePublic]
    total_messages: int


class WebSocketMessageType(str, Enum):
    MESSAGE = "message"
    SESSION_UPDATE = "session_update"
    TYPING = "typing"
    READ_RECEIPT = "read_receipt"
    ERROR = "error"


class WebSocketMessage(BaseModel):
    type: WebSocketMessageType
    session_id: Optional[int] = None
    content: Optional[str] = None
    sender_type: Optional[SenderType] = None
    sender_id: Optional[int] = None
    timestamp: Optional[datetime] = None
    data: Optional[dict] = None
