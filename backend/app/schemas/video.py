from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.user import UserPublic


class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    pet_id: Optional[int] = None


class VideoCreate(VideoBase):
    video_url: str
    thumbnail_url: Optional[str] = None
    duration: int = 0
    file_size: int = 0


class VideoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None


class VideoReview(BaseModel):
    review_comment: Optional[str] = None


class VideoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    video_url: str
    thumbnail_url: Optional[str]
    user_id: int
    pet_id: Optional[int]
    status: str
    review_comment: Optional[str]
    review_by: Optional[int]
    reviewed_at: Optional[datetime]
    likes_count: int
    views_count: int
    comments_count: int = 0
    heat_score: int = 0
    duration: int
    file_size: int
    created_at: datetime
    updated_at: datetime
    user: Optional[UserPublic] = None
    is_liked: bool = False

    class Config:
        from_attributes = True


class VideoPublic(BaseModel):
    id: int
    title: str
    description: Optional[str]
    video_url: str
    thumbnail_url: Optional[str]
    user_id: int
    pet_id: Optional[int]
    likes_count: int
    views_count: int
    comments_count: int = 0
    heat_score: int = 0
    duration: int
    created_at: datetime
    user: Optional[UserPublic] = None
    is_liked: bool = False

    class Config:
        from_attributes = True


class VideoUploadResponse(BaseModel):
    id: int
    title: str
    video_url: str
    thumbnail_url: Optional[str]
    status: str
    message: str


class VideoCommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class VideoCommentCreate(VideoCommentBase):
    parent_id: Optional[int] = Field(None, description="父评论ID，用于二级评论")
    reply_to_user_id: Optional[int] = Field(None, description="回复的用户ID")


class VideoCommentResponse(VideoCommentBase):
    id: int
    video_id: int
    user_id: int
    parent_id: Optional[int] = None
    reply_to_user_id: Optional[int] = None
    likes_count: int = 0
    dislikes_count: int = 0
    created_at: datetime
    user: Optional[UserPublic] = None
    reply_to_user: Optional[UserPublic] = None
    replies: Optional[list['VideoCommentResponse']] = None

    class Config:
        from_attributes = True


VideoCommentResponse.model_rebuild()
