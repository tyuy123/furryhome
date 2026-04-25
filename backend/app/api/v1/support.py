from typing import Optional
from datetime import datetime
from fastapi import (
    APIRouter, WebSocket, WebSocketDisconnect, 
    Depends, Query, Path, HTTPException, status
)
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import json

from app.database import get_db
from app.models import User, SessionStatus, SenderType
from app.core import (
    success_response,
    pagination_response,
    get_current_user,
    get_current_active_admin,
    logger
)
from app.core.websocket_manager import ws_manager
from app.services import support_service
from app.schemas.support import (
    SupportSessionPublic, SupportMessagePublic,
    SupportSessionCreate, SupportSessionDetail,
    WebSocketMessageType, SenderType as SchemaSenderType
)

router = APIRouter(prefix="/support", tags=["客服"])


def build_session_public(session, db: Session) -> SupportSessionPublic:
    user = db.query(User).filter(User.id == session.user_id).first()
    admin = None
    if session.admin_id:
        admin = db.query(User).filter(User.id == session.admin_id).first()
    
    messages, _ = support_service.get_session_messages(db, session.id, skip=0, limit=1)
    last_message = messages[-1].content if messages else None
    
    return SupportSessionPublic(
        id=session.id,
        user_id=session.user_id,
        admin_id=session.admin_id,
        status=SessionStatus(session.status),
        subject=session.subject,
        last_message_at=session.last_message_at,
        created_at=session.created_at,
        updated_at=session.updated_at,
        user_nickname=user.nickname if user else None,
        user_avatar_url=user.avatar_url if user else None,
        admin_nickname=admin.nickname if admin else None,
        admin_avatar_url=admin.avatar_url if admin else None,
        unread_count=0,
        last_message=last_message
    )


@router.get("/sessions")
def get_user_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    sessions, total = support_service.get_user_sessions(
        db, current_user.id, skip, limit
    )
    
    session_list = [build_session_public(s, db) for s in sessions]
    
    return pagination_response(
        data=session_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/sessions/{session_id}")
def get_session_detail(
    session_id: int = Path(..., ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = support_service.get_session_by_id(db, session_id)
    
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权限访问"
        )
    
    support_service.mark_messages_as_read(db, session_id, SenderType.USER)
    
    messages, total = support_service.get_session_messages(
        db, session_id, skip, limit
    )
    
    session_public = build_session_public(session, db)
    
    return success_response(
        data=SupportSessionDetail(
            session=session_public,
            messages=[SupportMessagePublic.model_validate(m) for m in messages],
            total_messages=total
        ),
        message="获取成功"
    )


@router.post("/sessions")
def create_session(
    data: SupportSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session, is_new = support_service.get_or_create_session(
        db, current_user.id, data.subject
    )
    
    session_public = build_session_public(session, db)
    
    if ws_manager.get_active_admins():
        await ws_manager.broadcast_to_admins({
            "type": "session_update",
            "action": "new" if is_new else "existing",
            "session": {
                "id": session.id,
                "user_id": session.user_id,
                "status": session.status,
                "subject": session.subject,
                "created_at": session.created_at.isoformat()
            }
        })
    
    return success_response(
        data={"session": session_public, "is_new": is_new},
        message="会话创建成功" if is_new else "获取会话成功"
    )


@router.post("/sessions/{session_id}/close")
def close_session(
    session_id: int = Path(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = support_service.get_session_by_id(db, session_id)
    
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在或无权限访问"
        )
    
    session = support_service.close_session(db, session_id)
    
    if ws_manager.get_active_admins():
        await ws_manager.broadcast_to_admins({
            "type": "session_update",
            "action": "closed",
            "session_id": session_id
        })
    
    return success_response(
        data={"session_id": session_id, "status": "closed"},
        message="会话已关闭"
    )


@router.get("/unread/count")
def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = support_service.get_unread_count(db, current_user.id, is_admin=False)
    return success_response(data={"unread_count": count}, message="获取成功")


@router.websocket("/ws")
async def websocket_user_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    from app.core.security import decode_access_token
    from app.core.exceptions import AuthenticationException
    
    try:
        payload = decode_access_token(token)
        user_id: int = payload.get("sub")
        if user_id is None:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    connection = await ws_manager.connect(websocket, user_id, is_admin=False)
    
    try:
        session, _ = support_service.get_or_create_session(db, user_id)
        
        await websocket.send_json({
            "type": "connected",
            "session_id": session.id,
            "session_status": session.status,
            "has_admin": session.admin_id is not None
        })
        
        while True:
            data = await websocket.receive_text()
            try:
                message_data = json.loads(data)
                msg_type = message_data.get("type")
                
                if msg_type == "message":
                    content = message_data.get("content", "").strip()
                    if not content:
                        continue
                    
                    session = support_service.get_session_by_id(db, message_data.get("session_id", session.id))
                    if not session:
                        session, _ = support_service.get_or_create_session(db, user_id)
                    
                    message = support_service.create_message(
                        db,
                        session.id,
                        SenderType.USER,
                        user_id,
                        content
                    )
                    
                    response_msg = {
                        "type": "message",
                        "id": message.id,
                        "session_id": message.session_id,
                        "sender_type": "user",
                        "sender_id": message.sender_id,
                        "content": message.content,
                        "is_read": message.is_read,
                        "created_at": message.created_at.isoformat()
                    }
                    
                    await websocket.send_json(response_msg)
                    
                    if session.admin_id and ws_manager.is_admin_online(session.admin_id):
                        await ws_manager.send_to_admin(response_msg)
                    else:
                        await ws_manager.broadcast_to_admins({
                            **response_msg,
                            "session_info": {
                                "id": session.id,
                                "user_id": session.user_id,
                                "user_nickname": user.nickname,
                                "status": session.status
                            }
                        })
                
                elif msg_type == "read_receipt":
                    session_id = message_data.get("session_id")
                    if session_id:
                        support_service.mark_messages_as_read(db, session_id, SenderType.USER)
                        
                        if session.admin_id and ws_manager.is_admin_online(session.admin_id):
                            await ws_manager.send_to_admin({
                                "type": "read_receipt",
                                "session_id": session_id,
                                "reader_type": "user",
                                "reader_id": user_id
                            })
                
                elif msg_type == "typing":
                    session_id = message_data.get("session_id", session.id)
                    if session.admin_id and ws_manager.is_admin_online(session.admin_id):
                        await ws_manager.send_to_admin({
                            "type": "typing",
                            "session_id": session_id,
                            "user_id": user_id,
                            "is_typing": message_data.get("is_typing", True)
                        })
            
            except json.JSONDecodeError:
                continue
            except Exception as e:
                logger.error(f"处理 WebSocket 消息失败: {e}")
    
    except WebSocketDisconnect:
        ws_manager.disconnect(user_id, is_admin=False)
    except Exception as e:
        logger.error(f"用户 WebSocket 连接错误: {e}")
        ws_manager.disconnect(user_id, is_admin=False)


@router.get("/admin/sessions")
def admin_get_sessions(
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_admin: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    if status:
        try:
            status_enum = SessionStatus(status)
        except ValueError:
            status_enum = None
    else:
        status_enum = None
    
    sessions, total = support_service.get_all_sessions(
        db, status_enum, skip, limit
    )
    
    session_list = []
    for s in sessions:
        session_public = build_session_public(s, db)
        session_public.unread_count = support_service.get_session_unread_count(
            db, s.id, SenderType.ADMIN
        )
        session_list.append(session_public)
    
    return pagination_response(
        data=session_list,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/admin/sessions/{session_id}")
def admin_get_session_detail(
    session_id: int = Path(..., ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    current_admin: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    session = support_service.get_session_by_id(db, session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    if session.status == SessionStatus.PENDING:
        support_service.assign_admin(db, session_id, current_admin.id)
    
    support_service.mark_messages_as_read(db, session_id, SenderType.ADMIN)
    
    messages, total = support_service.get_session_messages(
        db, session_id, skip, limit
    )
    
    session_public = build_session_public(session, db)
    session_public.unread_count = 0
    
    return success_response(
        data=SupportSessionDetail(
            session=session_public,
            messages=[SupportMessagePublic.model_validate(m) for m in messages],
            total_messages=total
        ),
        message="获取成功"
    )


@router.post("/admin/sessions/{session_id}/assign")
def admin_assign_session(
    session_id: int = Path(..., ge=1),
    current_admin: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    session = support_service.assign_admin(db, session_id, current_admin.id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    if ws_manager.is_user_online(session.user_id):
        await ws_manager.send_personal_message({
            "type": "session_update",
            "action": "assigned",
            "session_id": session_id,
            "admin_id": current_admin.id,
            "admin_nickname": current_admin.nickname
        }, session.user_id)
    
    return success_response(
        data=build_session_public(session, db),
        message="已接管会话"
    )


@router.post("/admin/sessions/{session_id}/close")
def admin_close_session(
    session_id: int = Path(..., ge=1),
    current_admin: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    session = support_service.close_session(db, session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    if ws_manager.is_user_online(session.user_id):
        await ws_manager.send_personal_message({
            "type": "session_update",
            "action": "closed",
            "session_id": session_id
        }, session.user_id)
    
    return success_response(
        data={"session_id": session_id, "status": "closed"},
        message="会话已关闭"
    )


@router.get("/admin/unread/count")
def admin_get_unread_count(
    current_admin: User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    count = support_service.get_unread_count(db, is_admin=True)
    return success_response(data={"unread_count": count}, message="获取成功")


@router.websocket("/admin/ws")
async def websocket_admin_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    from app.core.security import decode_access_token
    
    try:
        payload = decode_access_token(token)
        admin_id: int = payload.get("sub")
        if admin_id is None:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        admin = db.query(User).filter(User.id == admin_id, User.is_admin == True).first()
        if not admin:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    connection = await ws_manager.connect(websocket, admin_id, is_admin=True)
    
    try:
        pending_sessions, _ = support_service.get_pending_sessions(db, limit=10)
        
        await websocket.send_json({
            "type": "connected",
            "admin_id": admin_id,
            "pending_count": len(pending_sessions),
            "online_admins": list(ws_manager.get_active_admins())
        })
        
        while True:
            data = await websocket.receive_text()
            try:
                message_data = json.loads(data)
                msg_type = message_data.get("type")
                
                if msg_type == "message":
                    session_id = message_data.get("session_id")
                    content = message_data.get("content", "").strip()
                    
                    if not session_id or not content:
                        continue
                    
                    session = support_service.get_session_by_id(db, session_id)
                    if not session:
                        continue
                    
                    if session.status == SessionStatus.PENDING:
                        support_service.assign_admin(db, session_id, admin_id)
                        session = support_service.get_session_by_id(db, session_id)
                    
                    message = support_service.create_message(
                        db,
                        session_id,
                        SenderType.ADMIN,
                        admin_id,
                        content
                    )
                    
                    response_msg = {
                        "type": "message",
                        "id": message.id,
                        "session_id": message.session_id,
                        "sender_type": "admin",
                        "sender_id": message.sender_id,
                        "content": message.content,
                        "is_read": message.is_read,
                        "created_at": message.created_at.isoformat()
                    }
                    
                    await websocket.send_json(response_msg)
                    
                    if ws_manager.is_user_online(session.user_id):
                        await ws_manager.send_personal_message({
                            **response_msg,
                            "admin_info": {
                                "id": admin_id,
                                "nickname": admin.nickname,
                                "avatar_url": admin.avatar_url
                            }
                        }, session.user_id)
                
                elif msg_type == "read_receipt":
                    session_id = message_data.get("session_id")
                    if session_id:
                        support_service.mark_messages_as_read(db, session_id, SenderType.ADMIN)
                
                elif msg_type == "typing":
                    session_id = message_data.get("session_id")
                    if session_id:
                        session = support_service.get_session_by_id(db, session_id)
                        if session and ws_manager.is_user_online(session.user_id):
                            await ws_manager.send_personal_message({
                                "type": "typing",
                                "session_id": session_id,
                                "admin_id": admin_id,
                                "is_typing": message_data.get("is_typing", True)
                            }, session.user_id)
            
            except json.JSONDecodeError:
                continue
            except Exception as e:
                logger.error(f"处理管理员 WebSocket 消息失败: {e}")
    
    except WebSocketDisconnect:
        ws_manager.disconnect(admin_id, is_admin=True)
    except Exception as e:
        logger.error(f"管理员 WebSocket 连接错误: {e}")
        ws_manager.disconnect(admin_id, is_admin=True)
