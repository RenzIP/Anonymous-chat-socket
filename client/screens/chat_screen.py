"""
Chat room screen - Main chat interface
"""
import customtkinter as ctk
from typing import Callable, List, Dict, Optional
from datetime import datetime
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from client.components.message_bubble import MessageBubble, TypingIndicator
from client.utils.file_handler import select_file, validate_file, encode_file, decode_file, format_file_size


class ChatScreen(ctk.CTkFrame):
    """Main chat room interface"""
    
    def __init__(
        self,
        master,
        nickname: str,
        room_name: str,
        on_send_message: Callable[[str, Optional[str]], None],
        on_send_file: Callable[[str, str, int], None],
        on_leave_room: Callable,
        on_typing: Callable,
        on_reply: Callable[[str, str], None] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.nickname = nickname
        self.room_name = room_name
        self.on_send_message = on_send_message
        self.on_send_file = on_send_file
        self.on_leave_room = on_leave_room
        self.on_typing = on_typing
        
        self.online_users: List[str] = []
        self.reply_to: Optional[Dict] = None
        self.typing_timer = None
        self.last_typing_time = 0
        
        self.configure(fg_color="transparent")
        self._create_widgets()
    
    def _create_widgets(self):
        """Create chat screen widgets"""
        
        # Header bar
        header = ctk.CTkFrame(self, fg_color="#1f2937", corner_radius=0, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Back button
        back_btn = ctk.CTkButton(
            header_inner,
            text="← Back",
            width=80,
            height=36,
            font=("Segoe UI", 12),
            fg_color="#374151",
            hover_color="#4b5563",
            corner_radius=8,
            command=self.on_leave_room
        )
        back_btn.pack(side="left")
        
        # Room name
        room_label = ctk.CTkLabel(
            header_inner,
            text=f"💬 {self.room_name}",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        )
        room_label.pack(side="left", padx=20)
        
        # User info
        self.user_count_label = ctk.CTkLabel(
            header_inner,
            text="0 online",
            font=("Segoe UI", 12),
            text_color="#9ca3af"
        )
        self.user_count_label.pack(side="right")
        
        # Main content area
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True)
        
        # Left: Messages area
        left_panel = ctk.CTkFrame(content, fg_color="transparent")
        left_panel.pack(side="left", fill="both", expand=True, padx=(20, 10), pady=20)
        
        # Messages container
        messages_container = ctk.CTkFrame(left_panel, fg_color="#111827", corner_radius=12)
        messages_container.pack(fill="both", expand=True)
        
        # Scrollable messages
        self.messages_scroll = ctk.CTkScrollableFrame(
            messages_container,
            fg_color="transparent"
        )
        self.messages_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Typing indicator
        self.typing_indicator = TypingIndicator(messages_container)
        self.typing_indicator.pack(fill="x", padx=10, pady=(0, 5))
        
        # Reply preview (hidden by default)
        self.reply_frame = ctk.CTkFrame(left_panel, fg_color="#374151", corner_radius=8, height=40)
        self.reply_frame.pack_propagate(False)
        
        reply_inner = ctk.CTkFrame(self.reply_frame, fg_color="transparent")
        reply_inner.pack(fill="both", expand=True, padx=10)
        
        self.reply_label = ctk.CTkLabel(
            reply_inner,
            text="",
            font=("Segoe UI", 11),
            text_color="#9ca3af"
        )
        self.reply_label.pack(side="left", pady=8)
        
        cancel_reply_btn = ctk.CTkButton(
            reply_inner,
            text="✕",
            width=24,
            height=24,
            font=("Segoe UI", 12),
            fg_color="transparent",
            hover_color="#4b5563",
            command=self._cancel_reply
        )
        cancel_reply_btn.pack(side="right", pady=8)
        
        # Input area
        input_frame = ctk.CTkFrame(left_panel, fg_color="#1f2937", corner_radius=12, height=60)
        input_frame.pack(fill="x", pady=(10, 0))
        input_frame.pack_propagate(False)
        
        input_inner = ctk.CTkFrame(input_frame, fg_color="transparent")
        input_inner.pack(fill="both", expand=True, padx=10, pady=10)
        
        # File button
        file_btn = ctk.CTkButton(
            input_inner,
            text="📎",
            width=40,
            height=40,
            font=("Segoe UI", 16),
            fg_color="#374151",
            hover_color="#4b5563",
            corner_radius=8,
            command=self._handle_file_select
        )
        file_btn.pack(side="left", padx=(0, 8))
        
        # Message entry
        self.message_entry = ctk.CTkEntry(
            input_inner,
            height=40,
            font=("Segoe UI", 13),
            placeholder_text="Type a message...",
            corner_radius=10
        )
        self.message_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.message_entry.bind("<Return>", lambda e: self._send_message())
        self.message_entry.bind("<KeyRelease>", self._handle_typing)
        
        # Emoji button
        emoji_btn = ctk.CTkButton(
            input_inner,
            text="😊",
            width=40,
            height=40,
            font=("Segoe UI", 16),
            fg_color="#374151",
            hover_color="#4b5563",
            corner_radius=8,
            command=self._show_emoji_picker
        )
        emoji_btn.pack(side="left", padx=(0, 8))
        
        # Send button
        send_btn = ctk.CTkButton(
            input_inner,
            text="➤",
            width=50,
            height=40,
            font=("Segoe UI", 16),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            corner_radius=8,
            command=self._send_message
        )
        send_btn.pack(side="right")
        
        # Right: Online users sidebar
        right_panel = ctk.CTkFrame(content, fg_color="#1f2937", width=200, corner_radius=12)
        right_panel.pack(side="right", fill="y", padx=(10, 20), pady=20)
        right_panel.pack_propagate(False)
        
        users_title = ctk.CTkLabel(
            right_panel,
            text="👥 In this room",
            font=("Segoe UI", 13, "bold"),
            text_color="white"
        )
        users_title.pack(pady=(15, 10), padx=12, anchor="w")
        
        self.users_scroll = ctk.CTkScrollableFrame(
            right_panel,
            fg_color="transparent"
        )
        self.users_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 15))
    
    def add_message(
        self,
        sender: str,
        content: str,
        timestamp: str,
        msg_type: str = "text",
        reply_to: Optional[str] = None,
        file_name: Optional[str] = None,
        file_data: Optional[str] = None,
        file_size: Optional[int] = None,
        is_system: bool = False
    ):
        """Add a message to the chat"""
        is_own = sender == self.nickname
        
        bubble = MessageBubble(
            self.messages_scroll,
            sender=sender,
            content=content,
            timestamp=timestamp,
            msg_type=msg_type,
            is_own=is_own,
            is_system=is_system,
            reply_to_content=reply_to,
            file_name=file_name,
            file_data=file_data,
            file_size=file_size,
            on_reply=self._set_reply if not is_system else None,
            on_download=self._download_file
        )
        bubble.pack(fill="x", pady=4, anchor="e" if is_own else "w")
        
        # Auto-scroll to bottom
        self.after(100, lambda: self.messages_scroll._parent_canvas.yview_moveto(1.0))
    
    def add_system_message(self, content: str):
        """Add a system message"""
        self.add_message(
            sender="System",
            content=content,
            timestamp=datetime.now().isoformat(),
            is_system=True
        )
    
    def update_online_users(self, users: List[str]):
        """Update the online users sidebar"""
        self.online_users = users
        self.user_count_label.configure(text=f"{len(users)} online")
        
        # Clear existing
        for widget in self.users_scroll.winfo_children():
            widget.destroy()
        
        for user in users:
            is_self = user == self.nickname
            
            user_frame = ctk.CTkFrame(self.users_scroll, fg_color="transparent")
            user_frame.pack(fill="x", pady=2)
            
            indicator = ctk.CTkLabel(
                user_frame,
                text="●",
                font=("Segoe UI", 8),
                text_color="#10b981"
            )
            indicator.pack(side="left")
            
            name_text = f"{user} (you)" if is_self else user
            name_label = ctk.CTkLabel(
                user_frame,
                text=name_text,
                font=("Segoe UI", 11),
                text_color="#60a5fa" if is_self else "#d1d5db"
            )
            name_label.pack(side="left", padx=(6, 0))
    
    def show_typing(self, nickname: str):
        """Show typing indicator for a user"""
        self.typing_indicator.add_user(nickname)
        
        # Auto remove after 3 seconds
        self.after(3000, lambda: self.typing_indicator.remove_user(nickname))
    
    def _send_message(self):
        """Send the current message"""
        content = self.message_entry.get().strip()
        
        if not content:
            return
        
        reply_to_id = self.reply_to.get("id") if self.reply_to else None
        
        self.on_send_message(content, reply_to_id)
        self.message_entry.delete(0, "end")
        self._cancel_reply()
    
    def _set_reply(self, sender: str, content: str):
        """Set reply to a message"""
        self.reply_to = {"sender": sender, "content": content}
        
        preview = content[:40] + "..." if len(content) > 40 else content
        self.reply_label.configure(text=f"↩ Replying to {sender}: {preview}")
        self.reply_frame.pack(fill="x", pady=(10, 0), before=self.message_entry.master.master)
    
    def _cancel_reply(self):
        """Cancel reply"""
        self.reply_to = None
        self.reply_frame.pack_forget()
    
    def _handle_typing(self, event):
        """Handle typing event"""
        current_time = datetime.now().timestamp()
        
        # Only send typing event every 2 seconds
        if current_time - self.last_typing_time > 2:
            self.last_typing_time = current_time
            self.on_typing()
    
    def _handle_file_select(self):
        """Handle file selection"""
        filepath = select_file()
        
        if not filepath:
            return
        
        is_valid, error = validate_file(filepath)
        
        if not is_valid:
            self.add_system_message(f"❌ {error}")
            return
        
        filename, data, size = encode_file(filepath)
        self.on_send_file(filename, data, size)
        self.add_system_message(f"📤 Sending file: {filename} ({format_file_size(size)})")
    
    def _download_file(self, filename: str, file_data: str):
        """Download a file"""
        try:
            filepath = decode_file(filename, file_data)
            self.add_system_message(f"✅ File saved: {filepath}")
        except Exception as e:
            self.add_system_message(f"❌ Failed to save file: {e}")
    
    def _show_emoji_picker(self):
        """Show simple emoji picker"""
        picker = EmojiPicker(self, self._insert_emoji)
    
    def _insert_emoji(self, emoji: str):
        """Insert emoji into message entry"""
        current = self.message_entry.get()
        self.message_entry.delete(0, "end")
        self.message_entry.insert(0, current + emoji)


class EmojiPicker(ctk.CTkToplevel):
    """Simple emoji picker popup"""
    
    EMOJIS = [
        "😀", "😂", "😊", "😍", "🤔", "😎", "🙄", "😢",
        "😡", "🤯", "🥳", "😴", "🤗", "🤐", "😬", "🙃",
        "👍", "👎", "👏", "🙌", "✌️", "🤝", "💪", "🙏",
        "❤️", "💔", "💯", "✨", "🔥", "⭐", "💡", "🎉",
    ]
    
    def __init__(self, parent, on_select: Callable[[str], None]):
        super().__init__(parent)
        
        self.on_select = on_select
        
        self.title("Emoji")
        self.geometry("280x200")
        self.resizable(False, False)
        self.transient(parent)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create emoji picker widgets"""
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Grid of emojis
        for i, emoji in enumerate(self.EMOJIS):
            row, col = divmod(i, 8)
            
            btn = ctk.CTkButton(
                container,
                text=emoji,
                width=30,
                height=30,
                font=("Segoe UI", 16),
                fg_color="transparent",
                hover_color="#374151",
                command=lambda e=emoji: self._select(e)
            )
            btn.grid(row=row, column=col, padx=2, pady=2)
    
    def _select(self, emoji: str):
        """Select an emoji"""
        self.on_select(emoji)
        self.destroy()
