from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    receiver_id: int = Field(..., ge=1)
    content: str = Field(..., min_length=1, max_length=2000)


class MessageSendRequest(BaseModel):
    receiver_id: int = Field(..., ge=1)
    content: str = Field(..., min_length=1, max_length=2000)


class MessageReplyRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)


class MessagePublic(BaseModel):
    id: int
    conversation_id: int
    sender_id: int
    receiver_id: int
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MessagePublicWithUsers(BaseModel):
    id: int
    conversation_id: int
    sender_id: int
    receiver_id: int
    content: str
    is_read: bool
    created_at: datetime
    sender_username: Optional[str] = None
    sender_nickname: Optional[str] = None
    sender_avatar_url: Optional[str] = None
    receiver_username: Optional[str] = None
    receiver_nickname: Optional[str] = None
    receiver_avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class MessageConversationPublic(BaseModel):
    id: int
    user1_id: int
    user2_id: int
    last_message_at: datetime
    created_at: datetime
    unread_count: int = 0
    last_message: Optional[str] = None
    other_user_id: int = 0
    other_user_nickname: Optional[str] = None
    other_user_avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class ConversationDetail(BaseModel):
    conversation: MessageConversationPublic
    messages: list[MessagePublic]
    total_messages: int
