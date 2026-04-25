from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    image_url = Column(Text, nullable=False)
    description = Column(Text)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    heat_score = Column(Integer, default=0)
    is_featured = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="pets")
    likes = relationship("PetLike", back_populates="pet", cascade="all, delete-orphan")
    comments = relationship("PetComment", back_populates="pet", cascade="all, delete-orphan")
    videos = relationship("PetVideo", back_populates="pet", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Pet {self.name}>"


class PetLike(Base):
    __tablename__ = "pet_likes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    pet = relationship("Pet", back_populates="likes")
    user = relationship("User", back_populates="likes")

    def __repr__(self):
        return f"<PetComment pet_id={self.pet_id}, user_id={self.user_id}>"


class PetView(Base):
    __tablename__ = "pet_views"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    pet = relationship("Pet")
    user = relationship("User")

    def __repr__(self):
        return f"<PetView pet_id={self.pet_id}, user_id={self.user_id}>"


class PetCommentLike(Base):
    __tablename__ = "pet_comment_likes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    comment_id = Column(Integer, ForeignKey("pet_comments.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_like = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    comment = relationship("PetComment", back_populates="comment_likes")

    def __repr__(self):
        return f"<PetCommentLike comment_id={self.comment_id}, user_id={self.user_id}>"


class PetComment(Base):
    __tablename__ = "pet_comments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("pet_comments.id"), nullable=True)
    reply_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    content = Column(Text, nullable=False)
    likes_count = Column(Integer, default=0)
    dislikes_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    pet = relationship("Pet", back_populates="comments")
    user = relationship("User", back_populates="comments", foreign_keys=[user_id])
    comment_likes = relationship("PetCommentLike", back_populates="comment", cascade="all, delete-orphan")
    parent_comment = relationship("PetComment", back_populates="replies", remote_side=[id])
    replies = relationship("PetComment", back_populates="parent_comment", cascade="all, delete-orphan")
    reply_to_user = relationship("User", foreign_keys=[reply_to_user_id])

    def __repr__(self):
        return f"<PetComment pet_id={self.pet_id}>"
