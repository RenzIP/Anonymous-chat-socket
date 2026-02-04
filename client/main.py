"""
Anonymous Chat Desktop Application
Main entry point
"""
import customtkinter as ctk
import sys
import os
import threading
from tkinter import messagebox

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import THEME_MODE, WINDOW_WIDTH, WINDOW_HEIGHT
from client.websocket_client import ChatClient
from client.screens.login_screen import LoginScreen
from client.screens.lobby_screen import LobbyScreen
from client.screens.chat_screen import ChatScreen
from client.utils.notifications import notify_new_message, notify_private_message


class AnonChatApp(ctk.CTk):
    """Main application class"""
    
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.title("Anonymous Chat")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(800, 600)
        
        # Theme
        ctk.set_appearance_mode(THEME_MODE)
        ctk.set_default_color_theme("blue")
        
        # State
        self.client = ChatClient()
        self.nickname = None
        self.current_screen = None
        self.rooms = []
        self.online_users = []
        self.private_chats = {}  # nickname -> list of messages
        
        # Setup callbacks
        self.client.on_message = self._handle_server_message
        self.client.on_connected = self._on_connected
        self.client.on_disconnected = self._on_disconnected
        self.client.on_error = self._on_error
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Show login screen
        self._show_login_screen()
        
        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _show_login_screen(self):
        """Show the login screen"""
        self._clear_screen()
        
        self.current_screen = LoginScreen(
            self,
            on_connect=self._connect
        )
        self.current_screen.grid(row=0, column=0, sticky="nsew")
    
    def _show_lobby_screen(self):
        """Show the lobby screen"""
        self._clear_screen()
        
        self.current_screen = LobbyScreen(
            self,
            nickname=self.nickname,
            on_join_room=self._join_room,
            on_create_room=self._create_room,
            on_private_chat=self._open_private_chat,
            on_logout=self._logout
        )
        self.current_screen.grid(row=0, column=0, sticky="nsew")
        
        # Update with current data
        self.current_screen.update_rooms(self.rooms)
        self.current_screen.update_online_users(self.online_users)
    
    def _show_chat_screen(self, room_name: str):
        """Show the chat screen for a room"""
        self._clear_screen()
        
        self.current_screen = ChatScreen(
            self,
            nickname=self.nickname,
            room_name=room_name,
            on_send_message=self._send_message,
            on_send_file=self._send_file,
            on_leave_room=self._leave_room,
            on_typing=self._send_typing
        )
        self.current_screen.grid(row=0, column=0, sticky="nsew")
    
    def _clear_screen(self):
        """Clear the current screen"""
        if self.current_screen:
            self.current_screen.destroy()
            self.current_screen = None
    
    def _connect(self, nickname: str):
        """Connect to the server"""
        self.nickname = nickname
        
        if hasattr(self.current_screen, 'show_connecting'):
            self.current_screen.show_connecting()
        
        self.client.connect(nickname)
    
    def _on_connected(self):
        """Callback when connected to server"""
        print(f"[+] Connected as {self.nickname}")
    
    def _on_disconnected(self):
        """Callback when disconnected from server"""
        print("[-] Disconnected from server")
        self.after(0, self._show_login_screen)
        self.after(100, lambda: messagebox.showwarning(
            "Disconnected",
            "Connection to server lost"
        ))
    
    def _on_error(self, error: str):
        """Callback on connection error"""
        print(f"[!] Error: {error}")
        if hasattr(self.current_screen, 'show_error'):
            self.after(0, lambda: self.current_screen.show_error(f"Connection failed: {error}"))
    
    def _handle_server_message(self, data: dict):
        """Handle messages from server"""
        msg_type = data.get("type")
        
        # Schedule UI updates on main thread
        self.after(0, lambda: self._process_message(data))
    
    def _process_message(self, data: dict):
        """Process server message on main thread"""
        msg_type = data.get("type")
        
        if msg_type == "registered":
            # Successfully registered, go to lobby
            self.rooms = data.get("rooms", [])
            self.online_users = data.get("online_users", [])
            self._show_lobby_screen()
        
        elif msg_type == "error":
            error_msg = data.get("message", "Unknown error")
            if hasattr(self.current_screen, 'show_error'):
                self.current_screen.show_error(error_msg)
            else:
                messagebox.showerror("Error", error_msg)
        
        elif msg_type == "room_list":
            self.rooms = data.get("rooms", [])
            if isinstance(self.current_screen, LobbyScreen):
                self.current_screen.update_rooms(self.rooms)
        
        elif msg_type == "room_created":
            # Refresh room list
            self.client.get_rooms()
        
        elif msg_type == "joined_room":
            room_name = data.get("room")
            online_users = data.get("online_users", [])
            history = data.get("history", [])
            
            self._show_chat_screen(room_name)
            self.current_screen.update_online_users(online_users)
            
            # Load history
            for msg in history:
                self.current_screen.add_message(
                    sender=msg.get("sender"),
                    content=msg.get("content"),
                    timestamp=msg.get("timestamp"),
                    msg_type=msg.get("msg_type", "text"),
                    file_name=msg.get("file_name"),
                    file_size=msg.get("file_size")
                )
        
        elif msg_type == "left_room":
            self.rooms = data.get("rooms", [])
            self._show_lobby_screen()
        
        elif msg_type == "user_joined":
            if isinstance(self.current_screen, ChatScreen):
                nickname = data.get("nickname")
                online_users = data.get("online_users", [])
                
                self.current_screen.add_system_message(f"👋 {nickname} joined the room")
                self.current_screen.update_online_users(online_users)
        
        elif msg_type == "user_left":
            if isinstance(self.current_screen, ChatScreen):
                nickname = data.get("nickname")
                online_users = data.get("online_users", [])
                
                self.current_screen.add_system_message(f"👋 {nickname} left the room")
                self.current_screen.update_online_users(online_users)
        
        elif msg_type == "message":
            if isinstance(self.current_screen, ChatScreen):
                msg = data.get("message", {})
                self.current_screen.add_message(
                    sender=msg.get("sender"),
                    content=msg.get("content"),
                    timestamp=msg.get("timestamp"),
                    msg_type=msg.get("msg_type", "text"),
                    reply_to=msg.get("reply_to")
                )
                
                # Desktop notification for other users' messages
                if msg.get("sender") != self.nickname:
                    notify_new_message(msg.get("sender"), msg.get("content"))
        
        elif msg_type == "file_message":
            if isinstance(self.current_screen, ChatScreen):
                msg = data.get("message", {})
                file_data = data.get("file_data")
                
                self.current_screen.add_message(
                    sender=msg.get("sender"),
                    content=msg.get("content"),
                    timestamp=msg.get("timestamp"),
                    msg_type="file",
                    file_name=msg.get("file_name"),
                    file_data=file_data,
                    file_size=msg.get("file_size")
                )
        
        elif msg_type == "private_message":
            from_user = data.get("from")
            content = data.get("content")
            
            notify_private_message(from_user, content)
            messagebox.showinfo(
                f"Private message from {from_user}",
                content
            )
        
        elif msg_type == "typing":
            if isinstance(self.current_screen, ChatScreen):
                nickname = data.get("nickname")
                if nickname != self.nickname:
                    self.current_screen.show_typing(nickname)
        
        elif msg_type == "online_users":
            self.online_users = data.get("users", [])
            if isinstance(self.current_screen, LobbyScreen):
                self.current_screen.update_online_users(self.online_users)
    
    def _join_room(self, room_name: str, password: str = None):
        """Join a chat room"""
        self.client.join_room(room_name, password)
    
    def _create_room(self, room_name: str, password: str = None):
        """Create a new room"""
        self.client.create_room(room_name, password)
    
    def _leave_room(self):
        """Leave the current room"""
        self.client.leave_room()
    
    def _send_message(self, content: str, reply_to: str = None):
        """Send a chat message"""
        self.client.send_message(content, reply_to)
    
    def _send_file(self, filename: str, data: str, size: int):
        """Send a file"""
        self.client.send_file(filename, data, size)
    
    def _send_typing(self):
        """Send typing indicator"""
        self.client.send_typing()
    
    def _open_private_chat(self, nickname: str):
        """Open private chat with a user"""
        dialog = PrivateMessageDialog(self, nickname, self._send_private_message)
    
    def _send_private_message(self, to: str, content: str):
        """Send a private message"""
        self.client.send_private_message(to, content)
    
    def _logout(self):
        """Logout and return to login screen"""
        self.client.disconnect()
        self.nickname = None
        self._show_login_screen()
    
    def _on_close(self):
        """Handle window close"""
        self.client.disconnect()
        self.destroy()


class PrivateMessageDialog(ctk.CTkToplevel):
    """Dialog for sending private message"""
    
    def __init__(self, parent, to_nickname: str, on_send):
        super().__init__(parent)
        
        self.to_nickname = to_nickname
        self.on_send = on_send
        
        self.title(f"Message to {to_nickname}")
        self.geometry("400x200")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        title = ctk.CTkLabel(
            container,
            text=f"Send private message to {self.to_nickname}",
            font=("Segoe UI", 14, "bold")
        )
        title.pack(pady=(0, 15))
        
        self.message_entry = ctk.CTkTextbox(
            container,
            height=80,
            font=("Segoe UI", 13)
        )
        self.message_entry.pack(fill="x", pady=(0, 15))
        
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x")
        
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=170,
            height=40,
            font=("Segoe UI", 12),
            fg_color="#374151",
            hover_color="#4b5563",
            command=self.destroy
        )
        cancel_btn.pack(side="left")
        
        send_btn = ctk.CTkButton(
            btn_frame,
            text="Send",
            width=170,
            height=40,
            font=("Segoe UI", 12, "bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            command=self._send
        )
        send_btn.pack(side="right")
    
    def _send(self):
        """Send the message"""
        content = self.message_entry.get("1.0", "end-1c").strip()
        
        if content:
            self.on_send(self.to_nickname, content)
            self.destroy()


def main():
    """Main entry point"""
    app = AnonChatApp()
    app.mainloop()


if __name__ == "__main__":
    main()
