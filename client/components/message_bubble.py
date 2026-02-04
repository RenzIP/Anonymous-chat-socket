"""
Message bubble component for chat display
"""
import customtkinter as ctk
from datetime import datetime
from typing import Optional, Callable
import os

# Try to import PIL for image previews
try:
    from PIL import Image
    import base64
    from io import BytesIO
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class MessageBubble(ctk.CTkFrame):
    """
    A message bubble widget for displaying chat messages
    """
    
    def __init__(
        self,
        master,
        sender: str,
        content: str,
        timestamp: str,
        msg_type: str = "text",
        is_own: bool = False,
        is_system: bool = False,
        reply_to_content: Optional[str] = None,
        file_name: Optional[str] = None,
        file_data: Optional[str] = None,
        file_size: Optional[int] = None,
        on_reply: Optional[Callable] = None,
        on_download: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.sender = sender
        self.content = content
        self.msg_type = msg_type
        self.is_own = is_own
        self.is_system = is_system
        self.file_name = file_name
        self.file_data = file_data
        self.file_size = file_size
        self.on_reply = on_reply
        self.on_download = on_download
        
        # Configure colors based on message type
        if is_system:
            self.configure(fg_color="transparent")
        elif is_own:
            self.configure(fg_color="#2563eb", corner_radius=12)
        else:
            self.configure(fg_color="#374151", corner_radius=12)
        
        self._create_widgets(sender, content, timestamp, reply_to_content)
    
    def _create_widgets(self, sender: str, content: str, timestamp: str, reply_to_content: Optional[str]):
        """Create message bubble widgets"""
        
        if self.is_system:
            # System message (centered, italic)
            label = ctk.CTkLabel(
                self,
                text=content,
                font=("Segoe UI", 12, "italic"),
                text_color="#9ca3af"
            )
            label.pack(pady=2)
            return
        
        # Main container with padding
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="x", padx=10, pady=6)
        
        # Header: sender name + timestamp
        header = ctk.CTkFrame(container, fg_color="transparent")
        header.pack(fill="x", anchor="w")
        
        sender_label = ctk.CTkLabel(
            header,
            text=sender,
            font=("Segoe UI", 11, "bold"),
            text_color="#60a5fa" if not self.is_own else "#bfdbfe"
        )
        sender_label.pack(side="left")
        
        # Parse and format timestamp
        try:
            dt = datetime.fromisoformat(timestamp)
            time_str = dt.strftime("%H:%M")
        except:
            time_str = timestamp[:5] if len(timestamp) > 5 else timestamp
        
        time_label = ctk.CTkLabel(
            header,
            text=time_str,
            font=("Segoe UI", 10),
            text_color="#9ca3af"
        )
        time_label.pack(side="left", padx=(8, 0))
        
        # Reply indicator
        if reply_to_content:
            reply_frame = ctk.CTkFrame(container, fg_color="#1f2937", corner_radius=6)
            reply_frame.pack(fill="x", pady=(4, 0), anchor="w")
            
            reply_label = ctk.CTkLabel(
                reply_frame,
                text=f"↩ {reply_to_content[:50]}..." if len(reply_to_content) > 50 else f"↩ {reply_to_content}",
                font=("Segoe UI", 10),
                text_color="#9ca3af"
            )
            reply_label.pack(padx=8, pady=4, anchor="w")
        
        # Content based on type
        if self.msg_type == "file":
            self._create_file_content(container)
        else:
            self._create_text_content(container, content)
        
        # Reply button (hover effect handled by binding)
        if self.on_reply and not self.is_system:
            reply_btn = ctk.CTkButton(
                container,
                text="↩ Reply",
                font=("Segoe UI", 10),
                width=60,
                height=24,
                fg_color="transparent",
                hover_color="#4b5563",
                command=lambda: self.on_reply(self.sender, self.content)
            )
            reply_btn.pack(anchor="e", pady=(4, 0))
    
    def _create_text_content(self, container, content: str):
        """Create text message content"""
        content_label = ctk.CTkLabel(
            container,
            text=content,
            font=("Segoe UI", 13),
            text_color="white",
            wraplength=400,
            justify="left"
        )
        content_label.pack(fill="x", pady=(4, 0), anchor="w")
    
    def _create_file_content(self, container):
        """Create file message content"""
        file_frame = ctk.CTkFrame(container, fg_color="#1f2937", corner_radius=8)
        file_frame.pack(fill="x", pady=(4, 0))
        
        # File icon based on extension
        ext = os.path.splitext(self.file_name)[1].lower() if self.file_name else ""
        icons = {
            ".png": "🖼️", ".jpg": "🖼️", ".jpeg": "🖼️", ".gif": "🖼️", ".webp": "🖼️",
            ".pdf": "📄", ".txt": "📝", ".doc": "📄", ".docx": "📄",
            ".zip": "📦", ".rar": "📦"
        }
        icon = icons.get(ext, "📎")
        
        # File info row
        info_row = ctk.CTkFrame(file_frame, fg_color="transparent")
        info_row.pack(fill="x", padx=10, pady=8)
        
        icon_label = ctk.CTkLabel(
            info_row,
            text=icon,
            font=("Segoe UI", 24)
        )
        icon_label.pack(side="left")
        
        # File name and size
        details = ctk.CTkFrame(info_row, fg_color="transparent")
        details.pack(side="left", padx=8, fill="x", expand=True)
        
        name_label = ctk.CTkLabel(
            details,
            text=self.file_name or "Unknown file",
            font=("Segoe UI", 12, "bold"),
            text_color="white"
        )
        name_label.pack(anchor="w")
        
        if self.file_size:
            size_str = self._format_size(self.file_size)
            size_label = ctk.CTkLabel(
                details,
                text=size_str,
                font=("Segoe UI", 10),
                text_color="#9ca3af"
            )
            size_label.pack(anchor="w")
        
        # Download button
        if self.on_download and self.file_data:
            download_btn = ctk.CTkButton(
                info_row,
                text="⬇ Download",
                font=("Segoe UI", 11),
                width=100,
                height=28,
                fg_color="#10b981",
                hover_color="#059669",
                command=lambda: self.on_download(self.file_name, self.file_data)
            )
            download_btn.pack(side="right")
        
        # Image preview for images
        if PIL_AVAILABLE and ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"] and self.file_data:
            try:
                image_data = base64.b64decode(self.file_data)
                image = Image.open(BytesIO(image_data))
                
                # Resize for preview
                max_size = (300, 200)
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                ctk_image = ctk.CTkImage(light_image=image, dark_image=image, size=image.size)
                
                preview_label = ctk.CTkLabel(file_frame, image=ctk_image, text="")
                preview_label.pack(padx=10, pady=(0, 8))
            except Exception as e:
                pass
    
    def _format_size(self, size: int) -> str:
        """Format file size for display"""
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"


class TypingIndicator(ctk.CTkFrame):
    """Typing indicator widget"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.label = ctk.CTkLabel(
            self,
            text="",
            font=("Segoe UI", 11, "italic"),
            text_color="#9ca3af"
        )
        self.label.pack(anchor="w", padx=10)
        
        self.typing_users = set()
    
    def add_user(self, nickname: str):
        """Add user to typing list"""
        self.typing_users.add(nickname)
        self._update_text()
    
    def remove_user(self, nickname: str):
        """Remove user from typing list"""
        self.typing_users.discard(nickname)
        self._update_text()
    
    def clear(self):
        """Clear all typing users"""
        self.typing_users.clear()
        self._update_text()
    
    def _update_text(self):
        """Update the typing indicator text"""
        if not self.typing_users:
            self.label.configure(text="")
        elif len(self.typing_users) == 1:
            user = list(self.typing_users)[0]
            self.label.configure(text=f"{user} is typing...")
        else:
            users = ", ".join(list(self.typing_users)[:3])
            self.label.configure(text=f"{users} are typing...")
