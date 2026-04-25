from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Request, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, MessageConversation, Message
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    limiter
)
from app.core.exceptions import BadRequestException, NotFoundException, ForbiddenException
from app.services import message_service
from app.schemas.message import (
    MessageSendRequest, MessageReplyRequest,
    MessagePublic, MessageConversationPublic, ConversationDetail
)

router = APIRouter(prefix="/messages", tags=["私信"], redirect_slashes=False)


def build_conversation_public(
    conversation: MessageConversation,
    current_user_id: int,
    db: Session
) -> MessageConversationPublic:
    other_user_id = conversation.user2_id if conversation.user1_id == current_user_id else conversation.user1_id
    
    other_user = db.query(User).filter(User.id == other_user_id).first()
    
    unread_count = message_service.get_conversation_unread_count(
        db, conversation.id, current_user_id
    )
    
    messages, _ = message_service.get_messages(db, conversation.id, skip=0, limit=1)
    last_message = messages[-1].content if messages else None
    
    return MessageConversationPublic(
        id=conversation.id,
        user1_id=conversation.user1_id,
        user2_id=conversation.user2_id,
        last_message_at=conversation.last_message_at,
        created_at=conversation.created_at,
        unread_count=unread_count,
        last_message=last_message,
        other_user_id=other_user_id,
        other_user_nickname=other_user.nickname if other_user else None,
        other_user_avatar_url=other_user.avatar_url if other_user else None
    )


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
    
    conversation_list = [
        build_conversation_public(conv, current_user.id, db)
        for conv in conversations
    ]
    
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
        raise NotFoundException("会话不存在或无权限访问")
    
    messages, total = message_service.get_messages(
        db, conversation_id, skip, limit
    )
    
    message_service.mark_as_read(db, conversation_id, current_user.id)
    
    conversation_public = build_conversation_public(conversation, current_user.id, db)
    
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
        raise BadRequestException("不能与自己创建会话")
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise NotFoundException("目标用户不存在")
    
    conversation, is_new = message_service.get_or_create_conversation(
        db, current_user.id, user_id
    )
    
    messages, total = message_service.get_messages(db, conversation.id, skip=0, limit=50)
    
    message_service.mark_as_read(db, conversation.id, current_user.id)
    
    conversation_public = build_conversation_public(conversation, current_user.id, db)
    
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
        raise BadRequestException("不能给自己发送消息")
    
    if not data.content or not data.content.strip():
        raise BadRequestException("消息内容不能为空")
    
    target_user = db.query(User).filter(User.id == data.receiver_id).first()
    if not target_user:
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
        raise BadRequestException("消息内容不能为空")
    
    message = message_service.send_message_in_conversation(
        db, conversation_id, current_user.id, data.content.strip()
    )
    
    if not message:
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


@router.get("/admin/conversations")
def admin_get_conversations(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user_id: Optional[int] = Query(None, ge=1),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    conversations, total = message_service.get_all_conversations(
        db, skip, limit, user_id
    )
    
    conversation_list = []
    for conv in conversations:
        user1 = db.query(User).filter(User.id == conv.user1_id).first()
        user2 = db.query(User).filter(User.id == conv.user2_id).first()
        
        messages, _ = message_service.get_messages(db, conv.id, skip=0, limit=1)
        last_message = messages[-1].content if messages else None
        
        conversation_list.append({
            "id": conv.id,
            "user1_id": conv.user1_id,
            "user1_nickname": user1.nickname if user1 else None,
            "user1_avatar": user1.avatar_url if user1 else None,
            "user2_id": conv.user2_id,
            "user2_nickname": user2.nickname if user2 else None,
            "user2_avatar": user2.avatar_url if user2 else None,
            "last_message": last_message,
            "last_message_at": conv.last_message_at,
            "created_at": conv.created_at
        })
    
    return pagination_response(
        data=conversation_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/admin/messages")
def admin_get_messages(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    conversation_id: Optional[int] = Query(None, ge=1),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    messages, total = message_service.get_all_messages(
        db, skip, limit, conversation_id
    )
    
    message_list = []
    for msg in messages:
        sender = db.query(User).filter(User.id == msg.sender_id).first()
        receiver = db.query(User).filter(User.id == msg.receiver_id).first()
        
        message_list.append({
            "id": msg.id,
            "conversation_id": msg.conversation_id,
            "sender_id": msg.sender_id,
            "sender_nickname": sender.nickname if sender else None,
            "sender_avatar": sender.avatar_url if sender else None,
            "receiver_id": msg.receiver_id,
            "receiver_nickname": receiver.nickname if receiver else None,
            "receiver_avatar": receiver.avatar_url if receiver else None,
            "content": msg.content,
            "is_read": msg.is_read,
            "created_at": msg.created_at
        })
    
    return pagination_response(
        data=message_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/admin/messages/{message_id}")
def admin_get_message_detail(
    message_id: int = Path(..., ge=1),
    current_user: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    message = message_service.get_message_by_id(db, message_id)
    if not message:
        raise NotFoundException("消息不存在")
    
    sender = db.query(User).filter(User.id == message.sender_id).first()
    receiver = db.query(User).filter(User.id == message.receiver_id).first()
    
    return success_response(
        data={
            "id": message.id,
            "conversation_id": message.conversation_id,
            "sender_id": message.sender_id,
            "sender_nickname": sender.nickname if sender else None,
            "sender_avatar": sender.avatar_url if sender else None,
            "receiver_id": message.receiver_id,
            "receiver_nickname": receiver.nickname if receiver else None,
            "receiver_avatar": receiver.avatar_url if receiver else None,
            "content": message.content,
            "is_read": message.is_read,
            "created_at": message.created_at
        },
        message="获取成功"
    )
