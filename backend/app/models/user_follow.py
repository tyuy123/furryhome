from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class UserFollow(Base):
    __tablename__ = "user_follows"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    following_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('follower_id', 'following_id', name='unique_user_follow'),
    )

    follower = relationship(
        "User",
        foreign_keys=[follower_id],
        back_populates="following"
    )
    following = relationship(
        "User",
        foreign_keys=[following_id],
        back_populates="followers"
    )

    def __repr__(self):
        return f"<UserFollow follower_id={self.follower_id} following_id={self.following_id}>"
