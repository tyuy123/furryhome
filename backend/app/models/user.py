from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50))
    avatar_url = Column(Text)
    bio = Column(Text)
    phone = Column(String(20))
    province = Column(String(50))
    city = Column(String(50))
    district = Column(String(50))
    address = Column(String(255))
    tagline = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")
    likes = relationship("PetLike", back_populates="user", cascade="all, delete-orphan")
    comments = relationship("PetComment", foreign_keys="PetComment.user_id", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    videos = relationship("PetVideo", foreign_keys="PetVideo.user_id", back_populates="user", cascade="all, delete-orphan")
    video_likes = relationship("VideoLike", back_populates="user", cascade="all, delete-orphan")
    video_comments = relationship("VideoComment", foreign_keys="VideoComment.user_id", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.username}>"
