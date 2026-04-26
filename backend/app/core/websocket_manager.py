from typing import Dict, Set, Optional
from fastapi import WebSocket
import json
from app.core.logger import logger


class WebSocketConnection:
    def __init__(self, websocket: WebSocket, user_id: int, is_admin: bool = False):
        self.websocket = websocket
        self.user_id = user_id
        self.is_admin = is_admin


class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocketConnection] = {}
        self.admin_connections: Dict[int, WebSocketConnection] = {}
        self.user_to_session: Dict[int, int] = {}

    async def connect(
        self, 
        websocket: WebSocket, 
        user_id: int, 
        is_admin: bool = False
    ) -> WebSocketConnection:
        await websocket.accept()
        connection = WebSocketConnection(websocket, user_id, is_admin)
        
        if is_admin:
            self.admin_connections[user_id] = connection
            logger.info(f"管理员 {user_id} 已连接到 WebSocket")
        else:
            self.active_connections[user_id] = connection
            logger.info(f"用户 {user_id} 已连接到 WebSocket")
        
        return connection

    def disconnect(self, user_id: int, is_admin: bool = False):
        if is_admin:
            if user_id in self.admin_connections:
                del self.admin_connections[user_id]
                logger.info(f"管理员 {user_id} 已断开 WebSocket 连接")
        else:
            if user_id in self.active_connections:
                del self.active_connections[user_id]
                logger.info(f"用户 {user_id} 已断开 WebSocket 连接")

    async def send_personal_message(self, message: dict, user_id: int):
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].websocket.send_json(message)
            except Exception as e:
                logger.error(f"发送消息给用户 {user_id} 失败: {e}")
                self.disconnect(user_id)

    async def send_to_admin(self, message: dict):
        for admin_id, connection in self.admin_connections.items():
            try:
                await connection.websocket.send_json(message)
            except Exception as e:
                logger.error(f"发送消息给管理员 {admin_id} 失败: {e}")
                self.disconnect(admin_id, is_admin=True)

    async def broadcast_to_admins(self, message: dict):
        await self.send_to_admin(message)

    def get_connection(self, user_id: int, is_admin: bool = False) -> Optional[WebSocketConnection]:
        if is_admin:
            return self.admin_connections.get(user_id)
        return self.active_connections.get(user_id)

    def get_active_users(self) -> Set[int]:
        return set(self.active_connections.keys())

    def get_active_admins(self) -> Set[int]:
        return set(self.admin_connections.keys())

    def is_user_online(self, user_id: int) -> bool:
        return user_id in self.active_connections

    def is_admin_online(self, admin_id: int) -> bool:
        return admin_id in self.admin_connections


ws_manager = WebSocketManager()
