from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class VirtualPetAdopt(BaseModel):
    name: Optional[str] = Field(None, max_length=100, description="宠物昵称，不填则使用默认名")


class VirtualPetFeed(BaseModel):
    food_amount: int = Field(1, ge=1, le=10, description="喂食的猫粮数量，每次1-10份")


class VirtualPetRename(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="新的宠物昵称")


class VirtualPetResponse(BaseModel):
    id: int
    user_id: int
    name: str
    hunger: int
    hunger_status: str
    is_dead: bool
    pet_type: str
    created_at: datetime
    last_feed_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class VirtualPetDetailResponse(VirtualPetResponse):
    minutes_to_starve: Optional[int] = None
    can_feed: bool = True


class AdoptResult(BaseModel):
    success: bool
    pet: Optional[VirtualPetResponse] = None
    message: str


class FeedResult(BaseModel):
    success: bool
    hunger_before: int
    hunger_after: int
    hunger_status: str
    message: str
