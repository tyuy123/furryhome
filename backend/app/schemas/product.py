from datetime import datetime
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    image_url: str
    images: Optional[str] = None
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0)
    original_price: Optional[Decimal] = Field(None, gt=0)
    stock: int = Field(0, ge=0)
    category_id: Optional[int] = Field(None, ge=1)
    is_featured: int = Field(0, ge=0, le=1)
    is_active: int = Field(1, ge=0, le=1)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    image_url: Optional[str] = None
    images: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0)
    original_price: Optional[Decimal] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    category_id: Optional[int] = Field(None, ge=1)
    is_featured: Optional[int] = Field(None, ge=0, le=1)
    is_active: Optional[int] = Field(None, ge=0, le=1)


class ProductResponse(ProductBase):
    id: int
    category_name: Optional[str] = None
    sales_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProductPublic(BaseModel):
    id: int
    name: str
    image_url: str
    images: Optional[str] = None
    description: Optional[str]
    price: Decimal
    original_price: Optional[Decimal]
    stock: int
    category_id: Optional[int] = None
    category: Optional[str] = None
    category_name: Optional[str] = None
    is_featured: int
    is_active: int
    sales_count: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
