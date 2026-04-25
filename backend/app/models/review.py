from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, DECIMAL, ForeignKey, SmallInteger
from sqlalchemy.orm import relationship
from app.database import Base


class ProductReview(Base):
    __tablename__ = "product_reviews"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    rating = Column(SmallInteger, nullable=False)
    content = Column(Text)
    images = Column(Text)
    is_anonymous = Column(Boolean, default=False)
    
    like_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    
    is_visible = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    follow_content = Column(Text)
    follow_images = Column(Text)
    follow_created_at = Column(DateTime)
    has_follow = Column(Boolean, default=False)

    user = relationship("User")
    product = relationship("Product")
    order = relationship("Order")
