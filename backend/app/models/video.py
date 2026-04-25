from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class VideoStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class PetVideo(Base):
    __tablename__ = "pet_videos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    video_url = Column(Text, nullable=False)
    thumbnail_url = Column(Text)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=True)
    status = Column(String(20), default=VideoStatus.PENDING.value, nullable=False)
    review_comment = Column(Text)
    review_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime)
    likes_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    heat_score = Column(Integer, default=0)
    duration = Column(Integer, default=0)
    file_size = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", foreign_keys=[user_id], back_populates="videos")
    reviewer = relationship("User", foreign_keys=[review_by])
    pet = relationship("Pet", back_populates="videos")
    likes = relationship("VideoLike", back_populates="video", cascade="all, delete-orphan")
    comments = relationship("VideoComment", back_populates="video", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PetVideo {self.title}>"


class VideoLike(Base):
    __tablename__ = "video_likes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey("pet_videos.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    video = relationship("PetVideo", back_populates="likes")
    user = relationship("User", back_populates="video_likes")

    def __repr__(self):
        return f"<VideoLike video_id={self.video_id}, user_id={self.user_id}>"


class VideoView(Base):
    __tablename__ = "video_views"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey("pet_videos.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    video = relationship("PetVideo")
    user = relationship("User")

    def __repr__(self):
        return f"<VideoView video_id={self.video_id}, user_id={self.user_id}>"


class VideoCommentLike(Base):
    __tablename__ = "video_comment_likes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    comment_id = Column(Integer, ForeignKey("video_comments.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_like = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    comment = relationship("VideoComment", back_populates="comment_likes")

    def __repr__(self):
        return f"<VideoCommentLike comment_id={self.comment_id}, user_id={self.user_id}>"


class VideoComment(Base):
    __tablename__ = "video_comments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    video_id = Column(Integer, ForeignKey("pet_videos.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("video_comments.id"), nullable=True)
    reply_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    content = Column(Text, nullable=False)
    likes_count = Column(Integer, default=0)
    dislikes_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    video = relationship("PetVideo", back_populates="comments")
    user = relationship("User", back_populates="video_comments", foreign_keys=[user_id])
    comment_likes = relationship("VideoCommentLike", back_populates="comment", cascade="all, delete-orphan")
    parent_comment = relationship("VideoComment", back_populates="replies", remote_side=[id])
    replies = relationship("VideoComment", back_populates="parent_comment", cascade="all, delete-orphan")
    reply_to_user = relationship("User", foreign_keys=[reply_to_user_id])

    def __repr__(self):
        return f"<VideoComment video_id={self.video_id}>"
