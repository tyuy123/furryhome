from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Text, Boolean, String, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class SessionStatus(str, enum.Enum):
    PENDING = "pending"
    ACTIVE = "active"
    CLOSED = "closed"


class SenderType(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class SupportSession(Base):
    __tablename__ = "support_sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    admin_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    status = Column(SQLEnum(SessionStatus), default=SessionStatus.PENDING, index=True)
    
    subject = Column(String(200), nullable=True)
    last_message_at = Column(DateTime, default=datetime.utcnow)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship(
        "User",
        foreign_keys="SupportSession.user_id",
        back_populates="support_sessions"
    )
    admin = relationship(
        "User",
        foreign_keys="SupportSession.admin_id"
    )
    messages = relationship(
        "SupportMessage",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="SupportMessage.created_at.asc()"
    )

    def __repr__(self):
        return f"<SupportSession user={self.user_id} status={self.status}>"


class SupportMessage(Base):
    __tablename__ = "support_messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("support_sessions.id"), nullable=False, index=True)
    
    sender_type = Column(SQLEnum(SenderType), nullable=False)
    sender_id = Column(Integer, nullable=False, index=True)
    
    content = Column(Text, nullable=False)
    
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship(
        "SupportSession",
        back_populates="messages"
    )

    def __repr__(self):
        return f"<SupportMessage session={self.session_id} type={self.sender_type}>"
