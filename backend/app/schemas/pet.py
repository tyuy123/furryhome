from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.user import UserPublic


class PetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    image_url: str
    description: Optional[str] = None
    is_featured: int = Field(0, ge=0, le=1)


class PetCreate(PetBase):
    pass


class PetUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    image_url: Optional[str] = None
    description: Optional[str] = None
    is_featured: Optional[int] = Field(None, ge=0, le=1)


class PetResponse(PetBase):
    id: int
    owner_id: int
    likes_count: int
    comments_count: int
    created_at: datetime
    updated_at: datetime
    owner: Optional[UserPublic] = None

    class Config:
        from_attributes = True


class PetPublic(BaseModel):
    id: int
    name: str
    image_url: str
    description: Optional[str]
    likes_count: int
    comments_count: int
    owner: Optional[UserPublic] = None

    class Config:
        from_attributes = True


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    pet_id: int
    user_id: int
    created_at: datetime
    user: Optional[UserPublic] = None

    class Config:
        from_attributes = True
