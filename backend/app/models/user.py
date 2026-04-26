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
    background_url = Column(Text)
    bio = Column(Text)
    phone = Column(String(20))
    province = Column(String(50))
    city = Column(String(50))
    district = Column(String(50))
    address = Column(String(255))
    tagline = Column(String(100))
    points = Column(Integer, default=0)
    total_points = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    follower_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")
    likes = relationship("PetLike", back_populates="user", cascade="all, delete-orphan")
    comments = relationship("PetComment", back_populates="user", foreign_keys="PetComment.user_id", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    videos = relationship("PetVideo", back_populates="user", foreign_keys="PetVideo.user_id", cascade="all, delete-orphan")
    video_likes = relationship("VideoLike", back_populates="user", cascade="all, delete-orphan")
    video_comments = relationship("VideoComment", back_populates="user", foreign_keys="VideoComment.user_id", cascade="all, delete-orphan")
    check_in_records = relationship("CheckInRecord", back_populates="user", cascade="all, delete-orphan")
    points_records = relationship("PointsRecord", back_populates="user", cascade="all, delete-orphan")
    points_orders = relationship("PointsOrder", back_populates="user", cascade="all, delete-orphan")
    support_sessions = relationship(
        "SupportSession",
        back_populates="user",
        foreign_keys="SupportSession.user_id",
        cascade="all, delete-orphan"
    )

    following = relationship(
        "UserFollow",
        back_populates="follower",
        foreign_keys="UserFollow.follower_id",
        cascade="all, delete-orphan"
    )
    followers = relationship(
        "UserFollow",
        back_populates="following",
        foreign_keys="UserFollow.following_id",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User {self.username}>"
