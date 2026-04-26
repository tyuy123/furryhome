from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field


class CheckInResponse(BaseModel):
    id: int
    user_id: int
    check_in_date: date
    points_earned: int
    streak_days: int
    created_at: datetime

    class Config:
        from_attributes = True


class CheckInStatus(BaseModel):
    today_checked: bool
    current_points: int
    total_points: int
    streak_days: int
    last_check_in: Optional[date] = None


class PointsRecordResponse(BaseModel):
    id: int
    user_id: int
    points: int
    balance_before: int
    balance_after: int
    type: str
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PointsProductBase(BaseModel):
    name: str
    image_url: str
    description: Optional[str] = None
    points_price: int
    stock: int = 0
    category: str = "default"


class PointsProductResponse(PointsProductBase):
    id: int
    sales_count: int
    is_active: bool
    is_featured: bool
    sort_order: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PointsOrderBase(BaseModel):
    product_id: int
    quantity: int = 1
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    remark: Optional[str] = None


class PointsOrderCreate(PointsOrderBase):
    pass


class PointsOrderResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    product_id: int
    product_name: Optional[str] = None
    product_image: Optional[str] = None
    points_spent: int
    quantity: int
    status: str
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    remark: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
