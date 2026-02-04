"""
Data models for the chat application
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Any
import json


@dataclass
class Message:
    """Represents a chat message"""
    id: str
    sender: str
    content: str
    timestamp: datetime
    msg_type: str = "text"  # text, file, system
    reply_to: Optional[str] = None
    file_name: Optional[str] = None
    file_data: Optional[str] = None
    file_size: Optional[int] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "sender": self.sender,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "msg_type": self.msg_type,
            "reply_to": self.reply_to,
            "file_name": self.file_name,
            "file_size": self.file_size
        }


@dataclass
class User:
    """Represents a connected user"""
    nickname: str
    websocket: Any
    current_room: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "nickname": self.nickname,
            "current_room": self.current_room
        }


@dataclass
class Room:
    """Represents a chat room"""
    name: str
    password: Optional[str] = None
    users: List[str] = field(default_factory=list)
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def has_password(self) -> bool:
        return self.password is not None and self.password != ""
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "has_password": self.has_password,
            "user_count": len(self.users),
            "users": self.users
        }
