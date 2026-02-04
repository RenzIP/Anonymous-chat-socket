"""
Login/Nickname screen - Entry point for the chat app
"""
import customtkinter as ctk
import random
from typing import Callable


class LoginScreen(ctk.CTkFrame):
    """Login screen for entering nickname"""
    
    def __init__(self, master, on_connect: Callable[[str], None], **kwargs):
        super().__init__(master, **kwargs)
        
        self.on_connect = on_connect
        self.configure(fg_color="transparent")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create login screen widgets"""
        
        # Center container
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Logo/Title
        title_frame = ctk.CTkFrame(center_frame, fg_color="transparent")
        title_frame.pack(pady=(0, 40))
        
        logo_label = ctk.CTkLabel(
            title_frame,
            text="🔒",
            font=("Segoe UI", 64)
        )
        logo_label.pack()
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="Anonymous Chat",
            font=("Segoe UI", 32, "bold"),
            text_color="#60a5fa"
        )
        title_label.pack(pady=(10, 0))
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Chat freely, stay anonymous",
            font=("Segoe UI", 14),
            text_color="#9ca3af"
        )
        subtitle_label.pack(pady=(5, 0))
        
        # Input container
        input_frame = ctk.CTkFrame(center_frame, fg_color="#1f2937", corner_radius=16)
        input_frame.pack(fill="x", padx=20, pady=20)
        
        input_inner = ctk.CTkFrame(input_frame, fg_color="transparent")
        input_inner.pack(padx=30, pady=30)
        
        # Nickname label
        nick_label = ctk.CTkLabel(
            input_inner,
            text="Choose your nickname",
            font=("Segoe UI", 14),
            text_color="#d1d5db"
        )
        nick_label.pack(anchor="w", pady=(0, 8))
        
        # Nickname entry with random button
        entry_row = ctk.CTkFrame(input_inner, fg_color="transparent")
        entry_row.pack(fill="x")
        
        self.nickname_entry = ctk.CTkEntry(
            entry_row,
            width=280,
            height=45,
            font=("Segoe UI", 14),
            placeholder_text="Enter nickname...",
            corner_radius=10
        )
        self.nickname_entry.pack(side="left", padx=(0, 10))
        self.nickname_entry.bind("<Return>", lambda e: self._connect())
        
        random_btn = ctk.CTkButton(
            entry_row,
            text="🎲",
            width=45,
            height=45,
            font=("Segoe UI", 18),
            fg_color="#374151",
            hover_color="#4b5563",
            corner_radius=10,
            command=self._generate_random_nickname
        )
        random_btn.pack(side="left")
        
        # Connect button
        self.connect_btn = ctk.CTkButton(
            input_inner,
            text="Connect to Chat",
            width=340,
            height=50,
            font=("Segoe UI", 15, "bold"),
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            corner_radius=10,
            command=self._connect
        )
        self.connect_btn.pack(pady=(20, 0))
        
        # Status label
        self.status_label = ctk.CTkLabel(
            input_inner,
            text="",
            font=("Segoe UI", 12),
            text_color="#ef4444"
        )
        self.status_label.pack(pady=(10, 0))
        
        # Server info
        server_label = ctk.CTkLabel(
            center_frame,
            text="Server: localhost:8765",
            font=("Segoe UI", 11),
            text_color="#6b7280"
        )
        server_label.pack(pady=(20, 0))
    
    def _generate_random_nickname(self):
        """Generate a random anonymous nickname"""
        adjectives = [
            "Anonymous", "Shadow", "Silent", "Mystic", "Hidden",
            "Secret", "Unknown", "Phantom", "Ghost", "Stealth",
            "Masked", "Covert", "Veiled", "Cryptic", "Enigma"
        ]
        nouns = [
            "User", "Fox", "Wolf", "Owl", "Raven",
            "Tiger", "Dragon", "Phoenix", "Ninja", "Sage",
            "Knight", "Wizard", "Hunter", "Wanderer", "Seeker"
        ]
        
        nickname = f"{random.choice(adjectives)}{random.choice(nouns)}{random.randint(1, 999)}"
        
        self.nickname_entry.delete(0, "end")
        self.nickname_entry.insert(0, nickname)
    
    def _connect(self):
        """Attempt to connect with the entered nickname"""
        nickname = self.nickname_entry.get().strip()
        
        if not nickname:
            self.status_label.configure(text="Please enter a nickname")
            return
        
        if len(nickname) > 20:
            self.status_label.configure(text="Nickname too long (max 20 chars)")
            return
        
        if not nickname.replace("_", "").isalnum():
            self.status_label.configure(text="Only letters, numbers, and underscore allowed")
            return
        
        # Show connecting state
        self.connect_btn.configure(state="disabled", text="Connecting...")
        self.status_label.configure(text="", text_color="#ef4444")
        
        self.on_connect(nickname)
    
    def show_error(self, message: str):
        """Display an error message"""
        self.connect_btn.configure(state="normal", text="Connect to Chat")
        self.status_label.configure(text=message, text_color="#ef4444")
    
    def show_connecting(self):
        """Show connecting state"""
        self.connect_btn.configure(state="disabled", text="Connecting...")
        self.status_label.configure(text="Connecting to server...", text_color="#60a5fa")
