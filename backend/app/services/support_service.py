from typing import Optional, Tuple, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.models import (
    SupportSession, SupportMessage, 
    SessionStatus, SenderType, User
)
from app.core.logger import logger


class SupportService:
    
    @staticmethod
    def get_or_create_session(
        db: Session, 
        user_id: int,
        subject: Optional[str] = None
    ) -> Tuple[SupportSession, bool]:
        existing = db.query(SupportSession).filter(
            SupportSession.user_id == user_id,
            SupportSession.status.in_([SessionStatus.PENDING, SessionStatus.ACTIVE])
        ).first()
        
        if existing:
            return existing, False
        
        session = SupportSession(
            user_id=user_id,
            subject=subject or "用户咨询",
            status=SessionStatus.PENDING
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        logger.info(f"用户 {user_id} 创建了新的客服会话 #{session.id}")
        
        return session, True

    @staticmethod
    def get_session_by_id(
        db: Session, 
        session_id: int
    ) -> Optional[SupportSession]:
        return db.query(SupportSession).filter(
            SupportSession.id == session_id
        ).first()

    @staticmethod
    def get_user_sessions(
        db: Session, 
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[SupportSession], int]:
        query = db.query(SupportSession).filter(
            SupportSession.user_id == user_id
        ).order_by(SupportSession.updated_at.desc())
        
        total = query.count()
        sessions = query.offset(skip).limit(limit).all()
        
        return sessions, total

    @staticmethod
    def get_all_sessions(
        db: Session,
        status: Optional[SessionStatus] = None,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[SupportSession], int]:
        query = db.query(SupportSession).order_by(SupportSession.updated_at.desc())
        
        if status:
            query = query.filter(SupportSession.status == status)
        
        total = query.count()
        sessions = query.offset(skip).limit(limit).all()
        
        return sessions, total

    @staticmethod
    def get_pending_sessions(
        db: Session,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[SupportSession], int]:
        return SupportService.get_all_sessions(
            db, SessionStatus.PENDING, skip, limit
        )

    @staticmethod
    def assign_admin(
        db: Session,
        session_id: int,
        admin_id: int
    ) -> Optional[SupportSession]:
        session = SupportService.get_session_by_id(db, session_id)
        if not session:
            return None
        
        session.admin_id = admin_id
        session.status = SessionStatus.ACTIVE
        session.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(session)
        
        logger.info(f"管理员 {admin_id} 已接管会话 #{session_id}")
        return session

    @staticmethod
    def close_session(
        db: Session,
        session_id: int
    ) -> Optional[SupportSession]:
        session = SupportService.get_session_by_id(db, session_id)
        if not session:
            return None
        
        session.status = SessionStatus.CLOSED
        session.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(session)
        
        logger.info(f"会话 #{session_id} 已关闭")
        return session

    @staticmethod
    def create_message(
        db: Session,
        session_id: int,
        sender_type: SenderType,
        sender_id: int,
        content: str
    ) -> SupportMessage:
        message = SupportMessage(
            session_id=session_id,
            sender_type=sender_type,
            sender_id=sender_id,
            content=content
        )
        db.add(message)
        
        session = SupportService.get_session_by_id(db, session_id)
        if session:
            session.last_message_at = datetime.utcnow()
            session.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(message)
        
        return message

    @staticmethod
    def get_session_messages(
        db: Session,
        session_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[SupportMessage], int]:
        query = db.query(SupportMessage).filter(
            SupportMessage.session_id == session_id
        ).order_by(SupportMessage.created_at.asc())
        
        total = query.count()
        messages = query.offset(skip).limit(limit).all()
        
        return messages, total

    @staticmethod
    def mark_messages_as_read(
        db: Session,
        session_id: int,
        reader_type: SenderType
    ) -> int:
        unread_query = db.query(SupportMessage).filter(
            SupportMessage.session_id == session_id,
            SupportMessage.sender_type != reader_type,
            SupportMessage.is_read == False
        )
        
        count = unread_query.count()
        unread_query.update({"is_read": True}, synchronize_session=False)
        db.commit()
        
        return count

    @staticmethod
    def get_unread_count(
        db: Session,
        user_id: Optional[int] = None,
        is_admin: bool = False
    ) -> int:
        query = db.query(SupportMessage).filter(
            SupportMessage.is_read == False
        )
        
        if is_admin:
            query = query.filter(
                SupportMessage.sender_type == SenderType.USER
            )
        elif user_id:
            user_sessions = db.query(SupportSession.id).filter(
                SupportSession.user_id == user_id
            ).subquery()
            query = query.filter(
                SupportMessage.session_id.in_(user_sessions),
                SupportMessage.sender_type == SenderType.ADMIN
            )
        
        return query.count()

    @staticmethod
    def get_session_unread_count(
        db: Session,
        session_id: int,
        reader_type: SenderType
    ) -> int:
        return db.query(SupportMessage).filter(
            SupportMessage.session_id == session_id,
            SupportMessage.sender_type != reader_type,
            SupportMessage.is_read == False
        ).count()


support_service = SupportService()
