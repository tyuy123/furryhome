from typing import Optional
from fastapi import APIRouter, Depends, Query, Request, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    limiter
)
from app.services import message_service
from app.schemas.message import (
    MessageSendRequest, MessageReplyRequest,
    MessagePublic, MessageConversationPublic
)

router = APIRouter(prefix="/messages", tags=["私信"])


@router.get("/conversations")
@limiter.limit("60/minute")
def get_conversations(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversations, total = message_service.get_conversations(
        db, current_user.id, skip, limit
    )
    
    conversation_list = []
    for conv in conversations:
        other_user_id = conv.user2_id if conv.user1_id == current_user.id else conv.user1_id
        other_user = db.query(User).filter(User.id == other_user_id).first()
        unread_count = message_service.get_conversation_unread_count(db, conv.id, current_user.id)
        messages, _ = message_service.get_messages(db, conv.id, skip=0, limit=1)
        last_message = messages[-1].content if messages else None
        
        conversation_list.append(MessageConversationPublic(
            id=conv.id,
            user1_id=conv.user1_id,
            user2_id=conv.user2_id,
            last_message_at=conv.last_message_at,
            created_at=conv.created_at,
            unread_count=unread_count,
            last_message=last_message,
            other_user_id=other_user_id,
            other_user_nickname=other_user.nickname if other_user else None,
            other_user_avatar_url=other_user.avatar_url if other_user else None
        ))
    
    return pagination_response(
        data=conversation_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/unread/count")
@limiter.limit("100/minute")
def get_unread_count(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = message_service.get_unread_count(db, current_user.id)
    return success_response(data={"unread_count": count}, message="获取成功")


@router.get("/conversations/{conversation_id}")
@limiter.limit("60/minute")
def get_conversation_detail(
    request: Request,
    conversation_id: int = Path(..., ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = message_service.get_conversation(
        db, conversation_id, current_user.id
    )
    
    if not conversation:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("会话不存在或无权限访问")
    
    messages, total = message_service.get_messages(
        db, conversation_id, skip, limit
    )
    
    message_service.mark_as_read(db, conversation_id, current_user.id)
    
    other_user_id = conversation.user2_id if conversation.user1_id == current_user.id else conversation.user1_id
    other_user = db.query(User).filter(User.id == other_user_id).first()
    
    conversation_public = MessageConversationPublic(
        id=conversation.id,
        user1_id=conversation.user1_id,
        user2_id=conversation.user2_id,
        last_message_at=conversation.last_message_at,
        created_at=conversation.created_at,
        unread_count=0,
        last_message=None,
        other_user_id=other_user_id,
        other_user_nickname=other_user.nickname if other_user else None,
        other_user_avatar_url=other_user.avatar_url if other_user else None
    )
    
    return success_response(
        data={
            "conversation": conversation_public,
            "messages": [MessagePublic.model_validate(msg) for msg in messages],
            "total_messages": total
        },
        message="获取成功"
    )


@router.get("/conversations/with/{user_id}")
@limiter.limit("60/minute")
def get_or_create_conversation(
    request: Request,
    user_id: int = Path(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_id == current_user.id:
        from app.core.exceptions import BadRequestException
        raise BadRequestException("不能与自己创建会话")
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("目标用户不存在")
    
    conversation, is_new = message_service.get_or_create_conversation(
        db, current_user.id, user_id
    )
    
    messages, total = message_service.get_messages(db, conversation.id, skip=0, limit=50)
    
    message_service.mark_as_read(db, conversation.id, current_user.id)
    
    conversation_public = MessageConversationPublic(
        id=conversation.id,
        user1_id=conversation.user1_id,
        user2_id=conversation.user2_id,
        last_message_at=conversation.last_message_at,
        created_at=conversation.created_at,
        unread_count=0,
        last_message=None,
        other_user_id=user_id,
        other_user_nickname=target_user.nickname if target_user else None,
        other_user_avatar_url=target_user.avatar_url if target_user else None
    )
    
    return success_response(
        data={
            "conversation": conversation_public,
            "messages": [MessagePublic.model_validate(msg) for msg in messages],
            "total_messages": total,
            "is_new": is_new
        },
        message="获取成功"
    )


@router.post("/send")
@limiter.limit("30/minute")
def send_message(
    request: Request,
    data: MessageSendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if data.receiver_id == current_user.id:
        from app.core.exceptions import BadRequestException
        raise BadRequestException("不能给自己发送消息")
    
    if not data.content or not data.content.strip():
        from app.core.exceptions import BadRequestException
        raise BadRequestException("消息内容不能为空")
    
    target_user = db.query(User).filter(User.id == data.receiver_id).first()
    if not target_user:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("接收用户不存在")
    
    message = message_service.send_message(
        db, current_user.id, data.receiver_id, data.content.strip()
    )
    
    return success_response(
        data=MessagePublic.model_validate(message),
        message="发送成功"
    )


@router.post("/conversations/{conversation_id}/reply")
@limiter.limit("60/minute")
def reply_to_conversation(
    request: Request,
    data: MessageReplyRequest,
    conversation_id: int = Path(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not data.content or not data.content.strip():
        from app.core.exceptions import BadRequestException
        raise BadRequestException("消息内容不能为空")
    
    message = message_service.send_message_in_conversation(
        db, conversation_id, current_user.id, data.content.strip()
    )
    
    if not message:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("会话不存在或无权限")
    
    return success_response(
        data=MessagePublic.model_validate(message),
        message="发送成功"
    )


@router.post("/conversations/{conversation_id}/mark-read")
@limiter.limit("30/minute")
def mark_conversation_read(
    request: Request,
    conversation_id: int = Path(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = message_service.mark_as_read(db, conversation_id, current_user.id)
    return success_response(
        data={"marked_count": count},
        message="标记成功"
    )
