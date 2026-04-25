from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    order_id: int = Field(..., ge=1)
    rating: int = Field(..., ge=1, le=5)
    content: Optional[str] = Field(None, max_length=1000)
    images: Optional[str] = None
    is_anonymous: bool = False


class FollowReviewCreate(BaseModel):
    review_id: int = Field(..., ge=1)
    content: Optional[str] = Field(None, max_length=1000)
    images: Optional[str] = None


class ReviewResponse(BaseModel):
    id: int
    order_id: int
    product_id: int
    user_id: int
    rating: int
    content: Optional[str]
    images: Optional[str]
    is_anonymous: bool
    like_count: int
    reply_count: int
    is_visible: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    follow_content: Optional[str] = None
    follow_images: Optional[str] = None
    follow_created_at: Optional[datetime] = None
    has_follow: bool = False
    
    user_nickname: Optional[str] = None
    user_avatar: Optional[str] = None
    product_name: Optional[str] = None
    product_image: Optional[str] = None

    class Config:
        from_attributes = True


class ProductRatingStats(BaseModel):
    average_rating: float
    total_count: int
    rating_distribution: dict
