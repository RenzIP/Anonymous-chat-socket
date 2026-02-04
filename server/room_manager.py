"""
Room and user management for the chat server
"""
from typing import Dict, Optional, List, Set
from datetime import datetime
import uuid
from server.models import User, Room, Message


class RoomManager:
    """Manages chat rooms and user sessions"""
    
    def __init__(self):
        self.rooms: Dict[str, Room] = {}
        self.users: Dict[str, User] = {}  # nickname -> User
        self.websocket_to_user: Dict[any, str] = {}  # websocket -> nickname
        
        # Create default room
        self.create_room("General", None)
    
    def create_room(self, name: str, password: Optional[str] = None) -> Room:
        """Create a new chat room"""
        if name in self.rooms:
            return self.rooms[name]
        
        room = Room(name=name, password=password)
        self.rooms[name] = room
        return room
    
    def delete_room(self, name: str) -> bool:
        """Delete an empty room (except General)"""
        if name == "General":
            return False
        if name in self.rooms and len(self.rooms[name].users) == 0:
            del self.rooms[name]
            return True
        return False
    
    def get_room(self, name: str) -> Optional[Room]:
        """Get a room by name"""
        return self.rooms.get(name)
    
    def get_room_list(self) -> List[dict]:
        """Get list of all rooms"""
        return [room.to_dict() for room in self.rooms.values()]
    
    def register_user(self, nickname: str, websocket) -> User:
        """Register a new user"""
        user = User(nickname=nickname, websocket=websocket)
        self.users[nickname] = user
        self.websocket_to_user[websocket] = nickname
        return user
    
    def unregister_user(self, websocket) -> Optional[User]:
        """Unregister a user by websocket"""
        nickname = self.websocket_to_user.get(websocket)
        if nickname:
            user = self.users.get(nickname)
            if user and user.current_room:
                self.leave_room(nickname, user.current_room)
            
            del self.websocket_to_user[websocket]
            if nickname in self.users:
                del self.users[nickname]
            return user
        return None
    
    def get_user(self, nickname: str) -> Optional[User]:
        """Get a user by nickname"""
        return self.users.get(nickname)
    
    def get_user_by_websocket(self, websocket) -> Optional[User]:
        """Get a user by their websocket"""
        nickname = self.websocket_to_user.get(websocket)
        return self.users.get(nickname) if nickname else None
    
    def is_nickname_taken(self, nickname: str) -> bool:
        """Check if nickname is already in use"""
        return nickname in self.users
    
    def join_room(self, nickname: str, room_name: str, password: Optional[str] = None) -> tuple[bool, str]:
        """
        Add user to a room
        Returns (success, message)
        """
        room = self.rooms.get(room_name)
        if not room:
            return False, "Room not found"
        
        if room.has_password and room.password != password:
            return False, "Incorrect password"
        
        user = self.users.get(nickname)
        if not user:
            return False, "User not found"
        
        # Leave current room first
        if user.current_room:
            self.leave_room(nickname, user.current_room)
        
        # Join new room
        if nickname not in room.users:
            room.users.append(nickname)
        user.current_room = room_name
        
        return True, "Joined successfully"
    
    def leave_room(self, nickname: str, room_name: str) -> bool:
        """Remove user from a room"""
        room = self.rooms.get(room_name)
        if room and nickname in room.users:
            room.users.remove(nickname)
            
            user = self.users.get(nickname)
            if user:
                user.current_room = None
            
            # Delete empty rooms (except General)
            if len(room.users) == 0 and room_name != "General":
                self.delete_room(room_name)
            
            return True
        return False
    
    def get_room_users(self, room_name: str) -> List[str]:
        """Get list of users in a room"""
        room = self.rooms.get(room_name)
        return room.users if room else []
    
    def get_room_websockets(self, room_name: str) -> List:
        """Get websockets of all users in a room"""
        users_in_room = self.get_room_users(room_name)
        websockets = []
        for nickname in users_in_room:
            user = self.users.get(nickname)
            if user:
                websockets.append(user.websocket)
        return websockets
    
    def add_message(self, room_name: str, sender: str, content: str, 
                    msg_type: str = "text", reply_to: Optional[str] = None,
                    file_name: Optional[str] = None, file_data: Optional[str] = None,
                    file_size: Optional[int] = None) -> Optional[Message]:
        """Add a message to a room"""
        room = self.rooms.get(room_name)
        if not room:
            return None
        
        message = Message(
            id=str(uuid.uuid4()),
            sender=sender,
            content=content,
            timestamp=datetime.now(),
            msg_type=msg_type,
            reply_to=reply_to,
            file_name=file_name,
            file_data=file_data,
            file_size=file_size
        )
        room.messages.append(message)
        
        # Keep only last 100 messages
        if len(room.messages) > 100:
            room.messages = room.messages[-100:]
        
        return message
    
    def get_online_users(self) -> List[str]:
        """Get list of all online users"""
        return list(self.users.keys())
