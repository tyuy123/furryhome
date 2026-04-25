from datetime import datetime
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, Field


class OrderBase(BaseModel):
    receiver_name: Optional[str] = Field(None, max_length=50)
    receiver_phone: Optional[str] = Field(None, max_length=20)
    receiver_address: Optional[str] = None


class OrderCreate(OrderBase):
    product_id: int
    quantity: int = Field(1, ge=1)


class OrderUpdate(BaseModel):
    status: Optional[str] = None
    receiver_name: Optional[str] = None
    receiver_phone: Optional[str] = None
    receiver_address: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    user_name: Optional[str] = None
    user_nickname: Optional[str] = None
    product_id: int
    product_name: str
    product_image: Optional[str]
    product_price: Decimal
    quantity: int
    total_amount: Decimal
    status: str
    is_reviewed: bool = False
    receiver_name: Optional[str]
    receiver_phone: Optional[str]
    receiver_address: Optional[str]
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
