from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, DECIMAL, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from app.database import Base


class CheckInRecord(Base):
    __tablename__ = "check_in_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    check_in_date = Column(Date, nullable=False, index=True)
    points_earned = Column(Integer, default=100, nullable=False)
    streak_days = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="check_in_records")


class PointsRecord(Base):
    __tablename__ = "points_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    points = Column(Integer, nullable=False)
    balance_before = Column(Integer, default=0, nullable=False)
    balance_after = Column(Integer, default=0, nullable=False)
    type = Column(String(20), nullable=False)
    description = Column(String(200))
    source_id = Column(Integer)
    source_type = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="points_records")


class PointsProduct(Base):
    __tablename__ = "points_products"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    image_url = Column(Text, nullable=False)
    description = Column(Text)
    points_price = Column(Integer, nullable=False)
    original_price = Column(DECIMAL(10, 2))
    stock = Column(Integer, default=0, nullable=False)
    sales_count = Column(Integer, default=0, nullable=False)
    category = Column(String(50), default="default")
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    orders = relationship("PointsOrder", back_populates="product")


class PointsOrder(Base):
    __tablename__ = "points_orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("points_products.id"), nullable=False)
    points_spent = Column(Integer, nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    status = Column(String(20), default="pending")
    contact_name = Column(String(50))
    contact_phone = Column(String(20))
    address = Column(Text)
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="points_orders")
    product = relationship("PointsProduct", back_populates="orders")
