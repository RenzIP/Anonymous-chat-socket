"""
Message handlers for WebSocket events
"""
import json
from typing import Any, Dict, Optional
from datetime import datetime
from server.room_manager import RoomManager

# Global room manager instance
room_manager = RoomManager()


async def broadcast_to_room(room_name: str, message: dict, exclude_websocket=None):
    """Broadcast a message to all users in a room"""
    websockets = room_manager.get_room_websockets(room_name)
    for ws in websockets:
        if ws != exclude_websocket:
            try:
                await ws.send(json.dumps(message))
            except:
                pass


async def send_to_user(nickname: str, message: dict):
    """Send a message to a specific user"""
    user = room_manager.get_user(nickname)
    if user:
        try:
            await user.websocket.send(json.dumps(message))
        except:
            pass


async def handle_register(websocket, data: dict) -> dict:
    """Handle user registration with nickname"""
    nickname = data.get("nickname", "").strip()
    
    if not nickname:
        return {"type": "error", "message": "Nickname is required"}
    
    if len(nickname) > 20:
        return {"type": "error", "message": "Nickname too long (max 20 chars)"}
    
    if room_manager.is_nickname_taken(nickname):
        return {"type": "error", "message": "Nickname already taken"}
    
    room_manager.register_user(nickname, websocket)
    
    return {
        "type": "registered",
        "nickname": nickname,
        "rooms": room_manager.get_room_list(),
        "online_users": room_manager.get_online_users()
    }


async def handle_create_room(websocket, data: dict) -> dict:
    """Handle room creation"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user:
        return {"type": "error", "message": "Not registered"}
    
    room_name = (data.get("room_name") or "").strip()
    password = (data.get("password") or "").strip() or None
    
    if not room_name:
        return {"type": "error", "message": "Room name is required"}
    
    if len(room_name) > 30:
        return {"type": "error", "message": "Room name too long (max 30 chars)"}
    
    if room_manager.get_room(room_name):
        return {"type": "error", "message": "Room already exists"}
    
    room = room_manager.create_room(room_name, password)
    
    # Broadcast new room to all users
    for ws in room_manager.websocket_to_user.keys():
        try:
            await ws.send(json.dumps({
                "type": "room_created",
                "room": room.to_dict()
            }))
        except:
            pass
    
    return {
        "type": "room_created",
        "room": room.to_dict()
    }


async def handle_join_room(websocket, data: dict) -> dict:
    """Handle joining a room"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user:
        return {"type": "error", "message": "Not registered"}
    
    room_name = (data.get("room_name") or "").strip()
    password = (data.get("password") or "").strip() or None
    
    success, message = room_manager.join_room(user.nickname, room_name, password)
    
    if not success:
        return {"type": "error", "message": message}
    
    room = room_manager.get_room(room_name)
    
    # Notify room members
    await broadcast_to_room(room_name, {
        "type": "user_joined",
        "nickname": user.nickname,
        "room": room_name,
        "online_users": room.users
    }, exclude_websocket=websocket)
    
    # Send room history to the user (last 50 messages)
    history = []
    if room:
        for msg in room.messages[-50:]:
            history.append(msg.to_dict())
    
    return {
        "type": "joined_room",
        "room": room_name,
        "online_users": room.users if room else [],
        "history": history
    }


async def handle_leave_room(websocket, data: dict) -> dict:
    """Handle leaving a room"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user:
        return {"type": "error", "message": "Not registered"}
    
    room_name = user.current_room
    if not room_name:
        return {"type": "error", "message": "Not in any room"}
    
    room_manager.leave_room(user.nickname, room_name)
    
    # Notify remaining room members
    room = room_manager.get_room(room_name)
    await broadcast_to_room(room_name, {
        "type": "user_left",
        "nickname": user.nickname,
        "room": room_name,
        "online_users": room.users if room else []
    })
    
    return {
        "type": "left_room",
        "room": room_name,
        "rooms": room_manager.get_room_list()
    }


async def handle_message(websocket, data: dict) -> dict:
    """Handle sending a message"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user:
        return {"type": "error", "message": "Not registered"}
    
    if not user.current_room:
        return {"type": "error", "message": "Not in any room"}
    
    content = (data.get("content") or "").strip()
    reply_to = data.get("reply_to")
    
    if not content:
        return {"type": "error", "message": "Message cannot be empty"}
    
    if len(content) > 2000:
        return {"type": "error", "message": "Message too long (max 2000 chars)"}
    
    message = room_manager.add_message(
        user.current_room,
        user.nickname,
        content,
        msg_type="text",
        reply_to=reply_to
    )
    
    # Broadcast to room
    await broadcast_to_room(user.current_room, {
        "type": "message",
        "message": message.to_dict()
    })
    
    return {"type": "message_sent", "id": message.id}


async def handle_private_message(websocket, data: dict) -> dict:
    """Handle private messages"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user:
        return {"type": "error", "message": "Not registered"}
    
    to_nickname = (data.get("to") or "").strip()
    content = (data.get("content") or "").strip()
    
    if not to_nickname or not content:
        return {"type": "error", "message": "Recipient and content required"}
    
    target_user = room_manager.get_user(to_nickname)
    if not target_user:
        return {"type": "error", "message": "User not found"}
    
    message_data = {
        "type": "private_message",
        "from": user.nickname,
        "to": to_nickname,
        "content": content,
        "timestamp": datetime.now().isoformat()
    }
    
    # Send to target
    await send_to_user(to_nickname, message_data)
    
    return {
        "type": "private_message_sent",
        "to": to_nickname,
        "content": content,
        "timestamp": message_data["timestamp"]
    }


async def handle_typing(websocket, data: dict) -> dict:
    """Handle typing indicator"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user or not user.current_room:
        return None
    
    # Broadcast typing to room (except sender)
    await broadcast_to_room(user.current_room, {
        "type": "typing",
        "nickname": user.nickname
    }, exclude_websocket=websocket)
    
    return None


async def handle_file(websocket, data: dict) -> dict:
    """Handle file sharing"""
    user = room_manager.get_user_by_websocket(websocket)
    if not user:
        return {"type": "error", "message": "Not registered"}
    
    if not user.current_room:
        return {"type": "error", "message": "Not in any room"}
    
    filename = data.get("filename", "")
    file_data = data.get("data", "")
    file_size = data.get("size", 0)
    
    if not filename or not file_data:
        return {"type": "error", "message": "File data required"}
    
    # 5MB limit
    if file_size > 5 * 1024 * 1024:
        return {"type": "error", "message": "File too large (max 5MB)"}
    
    message = room_manager.add_message(
        user.current_room,
        user.nickname,
        f"Shared file: {filename}",
        msg_type="file",
        file_name=filename,
        file_data=file_data,
        file_size=file_size
    )
    
    # Broadcast to room (with file data)
    await broadcast_to_room(user.current_room, {
        "type": "file_message",
        "message": message.to_dict(),
        "file_data": file_data
    })
    
    return {"type": "file_sent", "id": message.id}


async def handle_get_rooms(websocket, data: dict) -> dict:
    """Get list of available rooms"""
    return {
        "type": "room_list",
        "rooms": room_manager.get_room_list()
    }


async def handle_get_online_users(websocket, data: dict) -> dict:
    """Get list of online users"""
    return {
        "type": "online_users",
        "users": room_manager.get_online_users()
    }


async def handle_disconnect(websocket):
    """Handle user disconnection"""
    user = room_manager.unregister_user(websocket)
    if user and user.current_room:
        room = room_manager.get_room(user.current_room)
        await broadcast_to_room(user.current_room, {
            "type": "user_left",
            "nickname": user.nickname,
            "room": user.current_room,
            "online_users": room.users if room else []
        })


# Message handler router
MESSAGE_HANDLERS = {
    "register": handle_register,
    "create_room": handle_create_room,
    "join_room": handle_join_room,
    "leave_room": handle_leave_room,
    "message": handle_message,
    "private_message": handle_private_message,
    "typing": handle_typing,
    "file": handle_file,
    "get_rooms": handle_get_rooms,
    "get_online_users": handle_get_online_users,
}


async def process_message(websocket, raw_message: str) -> Optional[dict]:
    """Process incoming WebSocket message"""
    try:
        data = json.loads(raw_message)
        msg_type = data.get("type")
        
        handler = MESSAGE_HANDLERS.get(msg_type)
        if handler:
            return await handler(websocket, data)
        else:
            return {"type": "error", "message": f"Unknown message type: {msg_type}"}
    
    except json.JSONDecodeError:
        return {"type": "error", "message": "Invalid JSON"}
    except Exception as e:
        return {"type": "error", "message": str(e)}
