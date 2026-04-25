from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.user import UserPublic


class PetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    image_url: str
    description: Optional[str] = None


class PetCreate(PetBase):
    pass


class PetUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    image_url: Optional[str] = None
    description: Optional[str] = None


class PetResponse(PetBase):
    id: int
    owner_id: int
    likes_count: int
    views_count: int = 0
    comments_count: int
    heat_score: int = 0
    is_featured: int
    created_at: datetime
    updated_at: datetime
    owner: Optional[UserPublic] = None
    is_liked: bool = False

    class Config:
        from_attributes = True


class PetPublic(BaseModel):
    id: int
    name: str
    image_url: str
    description: Optional[str]
    likes_count: int
    views_count: int = 0
    comments_count: int
    heat_score: int = 0
    is_featured: int
    owner: Optional[UserPublic] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class CommentCreate(CommentBase):
    parent_id: Optional[int] = Field(None, description="父评论ID，用于二级评论")
    reply_to_user_id: Optional[int] = Field(None, description="回复的用户ID")


class CommentResponse(CommentBase):
    id: int
    pet_id: int
    user_id: int
    parent_id: Optional[int] = None
    reply_to_user_id: Optional[int] = None
    likes_count: int = 0
    dislikes_count: int = 0
    created_at: datetime
    user: Optional[UserPublic] = None
    reply_to_user: Optional[UserPublic] = None
    replies: Optional[list['CommentResponse']] = None

    class Config:
        from_attributes = True


CommentResponse.model_rebuild()
