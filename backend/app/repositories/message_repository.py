from typing import Optional, List, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, and_

from app.models import MessageConversation, Message, User


class MessageRepository:
    def __init__(self):
        pass

    def get_or_create_conversation(
        self,
        db: Session,
        user1_id: int,
        user2_id: int
    ) -> Tuple[MessageConversation, bool]:
        if user1_id == user2_id:
            raise ValueError("不能与自己创建会话")
        
        smaller_id = min(user1_id, user2_id)
        larger_id = max(user1_id, user2_id)
        
        conversation = db.query(MessageConversation).filter(
            or_(
                and_(
                    MessageConversation.user1_id == smaller_id,
                    MessageConversation.user2_id == larger_id
                ),
                and_(
                    MessageConversation.user1_id == larger_id,
                    MessageConversation.user2_id == smaller_id
                )
            )
        ).first()
        
        is_new = False
        if not conversation:
            conversation = MessageConversation(
                user1_id=smaller_id,
                user2_id=larger_id
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            is_new = True
        
        return conversation, is_new

    def get_conversations_by_user(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[MessageConversation], int]:
        query = db.query(MessageConversation).filter(
            or_(
                MessageConversation.user1_id == user_id,
                MessageConversation.user2_id == user_id
            )
        )
        
        total = query.count()
        
        conversations = query.order_by(
            desc(MessageConversation.last_message_at)
        ).offset(skip).limit(limit).all()
        
        return conversations, total

    def get_conversation_by_id(
        self,
        db: Session,
        conversation_id: int,
        user_id: int
    ) -> Optional[MessageConversation]:
        return db.query(MessageConversation).filter(
            MessageConversation.id == conversation_id,
            or_(
                MessageConversation.user1_id == user_id,
                MessageConversation.user2_id == user_id
            )
        ).first()

    def get_messages(
        self,
        db: Session,
        conversation_id: int,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[Message], int]:
        query = db.query(Message).filter(
            Message.conversation_id == conversation_id
        )
        
        total = query.count()
        
        messages = query.order_by(
            desc(Message.created_at)
        ).offset(skip).limit(limit).all()
        
        return list(reversed(messages)), total

    def create_message(
        self,
        db: Session,
        conversation_id: int,
        sender_id: int,
        receiver_id: int,
        content: str
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            sender_id=sender_id,
            receiver_id=receiver_id,
            content=content
        )
        db.add(message)
        
        conversation = db.query(MessageConversation).filter(
            MessageConversation.id == conversation_id
        ).first()
        if conversation:
            conversation.last_message_at = datetime.utcnow()
        
        db.commit()
        db.refresh(message)
        return message

    def mark_as_read(
        self,
        db: Session,
        conversation_id: int,
        user_id: int
    ) -> int:
        count = db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.receiver_id == user_id,
            Message.is_read == False
        ).update({"is_read": True}, synchronize_session=False)
        db.commit()
        return count

    def get_unread_count(
        self,
        db: Session,
        user_id: int
    ) -> int:
        return db.query(Message).filter(
            Message.receiver_id == user_id,
            Message.is_read == False
        ).count()

    def get_unread_count_by_conversation(
        self,
        db: Session,
        conversation_id: int,
        user_id: int
    ) -> int:
        return db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.receiver_id == user_id,
            Message.is_read == False
        ).count()

    def get_all_conversations(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        user_id: Optional[int] = None
    ) -> Tuple[List[MessageConversation], int]:
        query = db.query(MessageConversation)
        
        if user_id is not None:
            query = query.filter(
                or_(
                    MessageConversation.user1_id == user_id,
                    MessageConversation.user2_id == user_id
                )
            )
        
        total = query.count()
        conversations = query.order_by(
            desc(MessageConversation.created_at)
        ).offset(skip).limit(limit).all()
        
        return conversations, total

    def get_all_messages(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        conversation_id: Optional[int] = None
    ) -> Tuple[List[Message], int]:
        from sqlalchemy.orm import joinedload
        
        query = db.query(Message).options(
            joinedload(Message.sender),
            joinedload(Message.receiver),
            joinedload(Message.conversation)
        )
        
        if conversation_id is not None:
            query = query.filter(Message.conversation_id == conversation_id)
        
        total = query.count()
        messages = query.order_by(
            desc(Message.created_at)
        ).offset(skip).limit(limit).all()
        
        return messages, total

    def get_message_by_id(
        self,
        db: Session,
        message_id: int
    ) -> Optional[Message]:
        from sqlalchemy.orm import joinedload
        return db.query(Message).options(
            joinedload(Message.sender),
            joinedload(Message.receiver),
            joinedload(Message.conversation)
        ).filter(Message.id == message_id).first()


message_repository = MessageRepository()
