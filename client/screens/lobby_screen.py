"""
Lobby screen - Room list and room management
"""
import customtkinter as ctk
from typing import Callable, List, Dict, Optional


class RoomCard(ctk.CTkFrame):
    """Card widget for displaying a room"""
    
    def __init__(
        self, 
        master, 
        room_data: dict, 
        on_join: Callable[[str, Optional[str]], None],
        **kwargs
    ):
        super().__init__(master, fg_color="#374151", corner_radius=12, **kwargs)
        
        self.room_name = room_data.get("name", "Unknown")
        self.has_password = room_data.get("has_password", False)
        self.user_count = room_data.get("user_count", 0)
        self.on_join = on_join
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create room card widgets"""
        # Main row
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=12)
        
        # Room icon
        icon = "🔒" if self.has_password else "💬"
        icon_label = ctk.CTkLabel(
            row,
            text=icon,
            font=("Segoe UI", 24)
        )
        icon_label.pack(side="left")
        
        # Room info
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", padx=12, fill="x", expand=True)
        
        name_label = ctk.CTkLabel(
            info,
            text=self.room_name,
            font=("Segoe UI", 14, "bold"),
            text_color="white"
        )
        name_label.pack(anchor="w")
        
        users_label = ctk.CTkLabel(
            info,
            text=f"{self.user_count} user{'s' if self.user_count != 1 else ''} online",
            font=("Segoe UI", 11),
            text_color="#9ca3af"
        )
        users_label.pack(anchor="w")
        
        # Join button
        join_btn = ctk.CTkButton(
            row,
            text="Join",
            width=70,
            height=32,
            font=("Segoe UI", 12, "bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            corner_radius=8,
            command=self._handle_join
        )
        join_btn.pack(side="right")
    
    def _handle_join(self):
        """Handle join button click"""
        if self.has_password:
            # Show password dialog
            self._show_password_dialog()
        else:
            self.on_join(self.room_name, None)
    
    def _show_password_dialog(self):
        """Show password input dialog"""
        dialog = ctk.CTkInputDialog(
            text=f"Enter password for {self.room_name}:",
            title="Room Password"
        )
        password = dialog.get_input()
        
        if password:
            self.on_join(self.room_name, password)


class LobbyScreen(ctk.CTkFrame):
    """Lobby screen showing room list"""
    
    def __init__(
        self, 
        master,
        nickname: str,
        on_join_room: Callable[[str, Optional[str]], None],
        on_create_room: Callable[[str, Optional[str]], None],
        on_private_chat: Callable[[str], None],
        on_logout: Callable,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.nickname = nickname
        self.on_join_room = on_join_room
        self.on_create_room = on_create_room
        self.on_private_chat = on_private_chat
        self.on_logout = on_logout
        
        self.rooms: List[Dict] = []
        self.online_users: List[str] = []
        
        self.configure(fg_color="transparent")
        self._create_widgets()
    
    def _create_widgets(self):
        """Create lobby screen widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color="#1f2937", corner_radius=0, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Logo
        logo = ctk.CTkLabel(
            header_inner,
            text="🔒 Anonymous Chat",
            font=("Segoe UI", 18, "bold"),
            text_color="#60a5fa"
        )
        logo.pack(side="left")
        
        # User info
        user_frame = ctk.CTkFrame(header_inner, fg_color="transparent")
        user_frame.pack(side="right")
        
        user_label = ctk.CTkLabel(
            user_frame,
            text=f"👤 {self.nickname}",
            font=("Segoe UI", 13),
            text_color="#d1d5db"
        )
        user_label.pack(side="left", padx=(0, 15))
        
        logout_btn = ctk.CTkButton(
            user_frame,
            text="Logout",
            width=80,
            height=32,
            font=("Segoe UI", 12),
            fg_color="#ef4444",
            hover_color="#dc2626",
            corner_radius=8,
            command=self.on_logout
        )
        logout_btn.pack(side="left")
        
        # Main content area
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left: Room list
        left_panel = ctk.CTkFrame(content, fg_color="transparent")
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Room list header with create button
        rooms_header = ctk.CTkFrame(left_panel, fg_color="transparent")
        rooms_header.pack(fill="x", pady=(0, 15))
        
        rooms_title = ctk.CTkLabel(
            rooms_header,
            text="💬 Chat Rooms",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        )
        rooms_title.pack(side="left")
        
        create_btn = ctk.CTkButton(
            rooms_header,
            text="+ Create Room",
            width=120,
            height=32,
            font=("Segoe UI", 12, "bold"),
            fg_color="#10b981",
            hover_color="#059669",
            corner_radius=8,
            command=self._show_create_room_dialog
        )
        create_btn.pack(side="right")
        
        # Room list scrollable
        self.rooms_scroll = ctk.CTkScrollableFrame(
            left_panel,
            fg_color="#111827",
            corner_radius=12
        )
        self.rooms_scroll.pack(fill="both", expand=True)
        
        # Right: Online users
        right_panel = ctk.CTkFrame(content, fg_color="#1f2937", width=250, corner_radius=12)
        right_panel.pack(side="right", fill="y", padx=(10, 0))
        right_panel.pack_propagate(False)
        
        users_title = ctk.CTkLabel(
            right_panel,
            text="👥 Online Users",
            font=("Segoe UI", 14, "bold"),
            text_color="white"
        )
        users_title.pack(pady=(15, 10), padx=15, anchor="w")
        
        self.users_scroll = ctk.CTkScrollableFrame(
            right_panel,
            fg_color="transparent"
        )
        self.users_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 15))
    
    def update_rooms(self, rooms: List[Dict]):
        """Update the room list"""
        self.rooms = rooms
        
        # Clear existing
        for widget in self.rooms_scroll.winfo_children():
            widget.destroy()
        
        if not rooms:
            empty_label = ctk.CTkLabel(
                self.rooms_scroll,
                text="No rooms available\nCreate one to get started!",
                font=("Segoe UI", 13),
                text_color="#6b7280"
            )
            empty_label.pack(pady=40)
        else:
            for room in rooms:
                card = RoomCard(
                    self.rooms_scroll,
                    room,
                    on_join=self.on_join_room
                )
                card.pack(fill="x", pady=5, padx=5)
    
    def update_online_users(self, users: List[str]):
        """Update the online users list"""
        self.online_users = users
        
        # Clear existing
        for widget in self.users_scroll.winfo_children():
            widget.destroy()
        
        for user in users:
            is_self = user == self.nickname
            
            user_frame = ctk.CTkFrame(self.users_scroll, fg_color="transparent")
            user_frame.pack(fill="x", pady=2)
            
            # Online indicator
            indicator = ctk.CTkLabel(
                user_frame,
                text="●",
                font=("Segoe UI", 10),
                text_color="#10b981"
            )
            indicator.pack(side="left")
            
            # Username
            name_text = f"{user} (you)" if is_self else user
            name_label = ctk.CTkLabel(
                user_frame,
                text=name_text,
                font=("Segoe UI", 12),
                text_color="#d1d5db" if not is_self else "#60a5fa"
            )
            name_label.pack(side="left", padx=(8, 0))
            
            # DM button (not for self)
            if not is_self:
                dm_btn = ctk.CTkButton(
                    user_frame,
                    text="✉",
                    width=28,
                    height=28,
                    font=("Segoe UI", 12),
                    fg_color="#374151",
                    hover_color="#4b5563",
                    corner_radius=6,
                    command=lambda u=user: self.on_private_chat(u)
                )
                dm_btn.pack(side="right")
    
    def _show_create_room_dialog(self):
        """Show create room dialog"""
        dialog = CreateRoomDialog(self)
        result = dialog.get_result()
        
        if result:
            room_name, password = result
            self.on_create_room(room_name, password if password else None)


class CreateRoomDialog(ctk.CTkToplevel):
    """Dialog for creating a new room"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.result = None
        
        self.title("Create Room")
        self.geometry("400x300")
        self.resizable(False, False)
        
        # Center on parent
        self.transient(parent)
        self.grab_set()
        
        # Make sure window appears on top
        self.lift()
        self.focus_force()
        
        self._create_widgets()
        
        # Focus on name entry
        self.name_entry.focus_set()
        
        self.wait_window()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            container,
            text="Create New Room",
            font=("Segoe UI", 18, "bold")
        )
        title.pack(pady=(0, 20))
        
        # Room name
        name_label = ctk.CTkLabel(
            container,
            text="Room Name",
            font=("Segoe UI", 12)
        )
        name_label.pack(anchor="w")
        
        self.name_entry = ctk.CTkEntry(
            container,
            width=340,
            height=40,
            font=("Segoe UI", 13),
            placeholder_text="Enter room name..."
        )
        self.name_entry.pack(pady=(5, 15))
        self.name_entry.bind("<Return>", lambda e: self._create())
        
        # Password (optional)
        pass_label = ctk.CTkLabel(
            container,
            text="Password (optional)",
            font=("Segoe UI", 12)
        )
        pass_label.pack(anchor="w")
        
        self.pass_entry = ctk.CTkEntry(
            container,
            width=340,
            height=40,
            font=("Segoe UI", 13),
            placeholder_text="Leave empty for public room",
            show="•"
        )
        self.pass_entry.pack(pady=(5, 20))
        self.pass_entry.bind("<Return>", lambda e: self._create())
        
        # Buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=160,
            height=40,
            font=("Segoe UI", 13),
            fg_color="#374151",
            hover_color="#4b5563",
            command=self.destroy
        )
        cancel_btn.pack(side="left")
        
        create_btn = ctk.CTkButton(
            btn_frame,
            text="Create Room",
            width=160,
            height=40,
            font=("Segoe UI", 13, "bold"),
            fg_color="#10b981",
            hover_color="#059669",
            command=self._create
        )
        create_btn.pack(side="right")
    
    def _create(self):
        """Handle create button"""
        name = self.name_entry.get().strip()
        password = self.pass_entry.get().strip()
        
        if name:
            self.result = (name, password)
            self.destroy()
    
    def get_result(self):
        """Get the dialog result"""
        return self.result
