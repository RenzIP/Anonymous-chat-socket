"""
WebSocket client for connecting to chat server
"""
import asyncio
import websockets
import json
import threading
from typing import Callable, Optional, Dict, Any
from queue import Queue
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SERVER_URL


class ChatClient:
    """Async WebSocket client wrapper"""
    
    def __init__(self):
        self.websocket = None
        self.connected = False
        self.nickname = None
        self.current_room = None
        
        # Event callbacks
        self.on_message: Optional[Callable] = None
        self.on_connected: Optional[Callable] = None
        self.on_disconnected: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
        
        # Threading
        self.loop = None
        self.thread = None
        self.message_queue = Queue()
        self.running = False
    
    def connect(self, nickname: str):
        """Start connection in a separate thread"""
        self.nickname = nickname
        self.running = True
        self.thread = threading.Thread(target=self._run_async_loop, daemon=True)
        self.thread.start()
    
    def _run_async_loop(self):
        """Run async event loop in thread"""
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        
        try:
            self.loop.run_until_complete(self._connect_and_listen())
        except Exception as e:
            if self.on_error:
                self.on_error(str(e))
    
    async def _connect_and_listen(self):
        """Connect to server and listen for messages"""
        try:
            async with websockets.connect(SERVER_URL) as websocket:
                self.websocket = websocket
                self.connected = True
                
                # Register nickname
                await self._send({
                    "type": "register",
                    "nickname": self.nickname
                })
                
                if self.on_connected:
                    self.on_connected()
                
                # Process outgoing messages and incoming messages concurrently
                await asyncio.gather(
                    self._send_loop(),
                    self._receive_loop()
                )
        
        except websockets.exceptions.ConnectionClosed:
            self.connected = False
            if self.on_disconnected:
                self.on_disconnected()
        
        except Exception as e:
            self.connected = False
            if self.on_error:
                self.on_error(str(e))
    
    async def _send_loop(self):
        """Process outgoing message queue"""
        while self.running and self.connected:
            try:
                # Check queue for messages to send
                while not self.message_queue.empty():
                    message = self.message_queue.get_nowait()
                    await self._send(message)
                await asyncio.sleep(0.05)
            except:
                break
    
    async def _receive_loop(self):
        """Listen for incoming messages"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                if self.on_message:
                    self.on_message(data)
        except:
            pass
    
    async def _send(self, data: dict):
        """Send message to server"""
        if self.websocket and self.connected:
            await self.websocket.send(json.dumps(data))
    
    def send(self, data: dict):
        """Queue a message to send"""
        self.message_queue.put(data)
    
    def join_room(self, room_name: str, password: str = None):
        """Join a chat room"""
        self.current_room = room_name
        self.send({
            "type": "join_room",
            "room_name": room_name,
            "password": password
        })
    
    def leave_room(self):
        """Leave current room"""
        self.send({"type": "leave_room"})
        self.current_room = None
    
    def send_message(self, content: str, reply_to: str = None):
        """Send a chat message"""
        self.send({
            "type": "message",
            "content": content,
            "reply_to": reply_to
        })
    
    def send_private_message(self, to: str, content: str):
        """Send a private message"""
        self.send({
            "type": "private_message",
            "to": to,
            "content": content
        })
    
    def send_typing(self):
        """Send typing indicator"""
        self.send({"type": "typing"})
    
    def send_file(self, filename: str, data: str, size: int):
        """Send a file"""
        self.send({
            "type": "file",
            "filename": filename,
            "data": data,
            "size": size
        })
    
    def create_room(self, room_name: str, password: str = None):
        """Create a new room"""
        self.send({
            "type": "create_room",
            "room_name": room_name,
            "password": password
        })
    
    def get_rooms(self):
        """Request room list"""
        self.send({"type": "get_rooms"})
    
    def get_online_users(self):
        """Request online users list"""
        self.send({"type": "get_online_users"})
    
    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        self.connected = False
        if self.loop:
            self.loop.call_soon_threadsafe(self.loop.stop)
