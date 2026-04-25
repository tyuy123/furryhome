from typing import Optional, List, Tuple
from sqlalchemy.orm import Session

from app.models import MessageConversation, Message
from app.repositories.message_repository import message_repository


class MessageService:
    def __init__(self):
        self.repository = message_repository

    def get_or_create_conversation(
        self,
        db: Session,
        user1_id: int,
        user2_id: int
    ) -> Tuple[MessageConversation, bool]:
        return self.repository.get_or_create_conversation(db, user1_id, user2_id)

    def get_conversations(
        self,
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[MessageConversation], int]:
        return self.repository.get_conversations_by_user(db, user_id, skip, limit)

    def get_conversation(
        self,
        db: Session,
        conversation_id: int,
        user_id: int
    ) -> Optional[MessageConversation]:
        return self.repository.get_conversation_by_id(db, conversation_id, user_id)

    def get_messages(
        self,
        db: Session,
        conversation_id: int,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[Message], int]:
        return self.repository.get_messages(db, conversation_id, skip, limit)

    def send_message(
        self,
        db: Session,
        sender_id: int,
        receiver_id: int,
        content: str
    ) -> Message:
        conversation, _ = self.repository.get_or_create_conversation(
            db, sender_id, receiver_id
        )
        return self.repository.create_message(
            db, conversation.id, sender_id, receiver_id, content
        )

    def send_message_in_conversation(
        self,
        db: Session,
        conversation_id: int,
        sender_id: int,
        content: str
    ) -> Optional[Message]:
        conversation = db.query(MessageConversation).filter(
            MessageConversation.id == conversation_id
        ).first()
        
        if not conversation:
            return None
        
        receiver_id = conversation.user2_id if conversation.user1_id == sender_id else conversation.user1_id
        
        return self.repository.create_message(
            db, conversation_id, sender_id, receiver_id, content
        )

    def mark_as_read(
        self,
        db: Session,
        conversation_id: int,
        user_id: int
    ) -> int:
        return self.repository.mark_as_read(db, conversation_id, user_id)

    def get_unread_count(
        self,
        db: Session,
        user_id: int
    ) -> int:
        return self.repository.get_unread_count(db, user_id)

    def get_conversation_unread_count(
        self,
        db: Session,
        conversation_id: int,
        user_id: int
    ) -> int:
        return self.repository.get_unread_count_by_conversation(db, conversation_id, user_id)

    def get_all_conversations(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        user_id: Optional[int] = None
    ) -> Tuple[List[MessageConversation], int]:
        return self.repository.get_all_conversations(db, skip, limit, user_id)

    def get_all_messages(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 20,
        conversation_id: Optional[int] = None
    ) -> Tuple[List[Message], int]:
        return self.repository.get_all_messages(db, skip, limit, conversation_id)

    def get_message_by_id(
        self,
        db: Session,
        message_id: int
    ) -> Optional[Message]:
        return self.repository.get_message_by_id(db, message_id)


message_service = MessageService()
