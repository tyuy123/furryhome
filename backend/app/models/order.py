from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String(200), nullable=False)
    product_image = Column(Text)
    product_price = Column(DECIMAL(10, 2), nullable=False)
    quantity = Column(Integer, default=1)
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    
    status = Column(String(20), default="pending")
    
    receiver_name = Column(String(50))
    receiver_phone = Column(String(20))
    receiver_address = Column(Text)
    
    paid_at = Column(DateTime)
    shipped_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    is_active = Column(Boolean, default=True)
    is_reviewed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    product = relationship("Product")

    def __repr__(self):
        return f"<Order {self.order_no}>"
