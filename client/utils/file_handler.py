"""
File handling utilities for file sharing
"""
import base64
import os
from tkinter import filedialog
from typing import Optional, Tuple
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import MAX_FILE_SIZE, ALLOWED_FILE_TYPES


def select_file() -> Optional[str]:
    """
    Open file picker dialog
    
    Returns:
        Selected file path or None if cancelled
    """
    filetypes = [
        ("Images", "*.png *.jpg *.jpeg *.gif *.webp"),
        ("Documents", "*.pdf *.txt *.doc *.docx"),
        ("Archives", "*.zip *.rar"),
        ("All allowed files", " ".join(f"*{ext}" for ext in ALLOWED_FILE_TYPES))
    ]
    
    filepath = filedialog.askopenfilename(
        title="Select file to share",
        filetypes=filetypes
    )
    
    return filepath if filepath else None


def validate_file(filepath: str) -> Tuple[bool, str]:
    """
    Validate file for sharing
    
    Args:
        filepath: Path to file
    
    Returns:
        (is_valid, error_message)
    """
    if not os.path.exists(filepath):
        return False, "File not found"
    
    # Check file size
    file_size = os.path.getsize(filepath)
    if file_size > MAX_FILE_SIZE:
        max_mb = MAX_FILE_SIZE / (1024 * 1024)
        return False, f"File too large (max {max_mb}MB)"
    
    # Check file extension
    _, ext = os.path.splitext(filepath)
    if ext.lower() not in ALLOWED_FILE_TYPES:
        return False, f"File type {ext} not allowed"
    
    return True, ""


def encode_file(filepath: str) -> Tuple[str, str, int]:
    """
    Encode file to base64
    
    Args:
        filepath: Path to file
    
    Returns:
        (filename, base64_data, file_size)
    """
    filename = os.path.basename(filepath)
    file_size = os.path.getsize(filepath)
    
    with open(filepath, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    
    return filename, data, file_size


def decode_file(filename: str, data: str, save_dir: str = None) -> str:
    """
    Decode base64 file and save
    
    Args:
        filename: Original filename
        data: Base64 encoded data
        save_dir: Directory to save (default: Downloads)
    
    Returns:
        Path to saved file
    """
    if save_dir is None:
        save_dir = os.path.expanduser("~/Downloads")
    
    os.makedirs(save_dir, exist_ok=True)
    
    # Handle duplicate filenames
    filepath = os.path.join(save_dir, filename)
    base, ext = os.path.splitext(filename)
    counter = 1
    
    while os.path.exists(filepath):
        filepath = os.path.join(save_dir, f"{base}_{counter}{ext}")
        counter += 1
    
    # Decode and save
    file_data = base64.b64decode(data)
    with open(filepath, "wb") as f:
        f.write(file_data)
    
    return filepath


def get_file_icon(filename: str) -> str:
    """Get emoji icon based on file type"""
    ext = os.path.splitext(filename)[1].lower()
    
    icons = {
        ".png": "🖼️",
        ".jpg": "🖼️",
        ".jpeg": "🖼️",
        ".gif": "🖼️",
        ".webp": "🖼️",
        ".pdf": "📄",
        ".txt": "📝",
        ".doc": "📄",
        ".docx": "📄",
        ".zip": "📦",
        ".rar": "📦",
    }
    
    return icons.get(ext, "📎")


def format_file_size(size: int) -> str:
    """Format file size for display"""
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    else:
        return f"{size / (1024 * 1024):.1f} MB"
