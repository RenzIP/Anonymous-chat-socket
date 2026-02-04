"""
Desktop notification utilities
"""
import sys
from typing import Optional

try:
    from plyer import notification
    NOTIFICATIONS_AVAILABLE = True
except ImportError:
    NOTIFICATIONS_AVAILABLE = False


def show_notification(title: str, message: str, timeout: int = 5):
    """
    Show a desktop notification
    
    Args:
        title: Notification title
        message: Notification message
        timeout: Duration in seconds
    """
    if not NOTIFICATIONS_AVAILABLE:
        print(f"[Notification] {title}: {message}")
        return
    
    try:
        notification.notify(
            title=title,
            message=message,
            app_name="Anon Chat",
            timeout=timeout
        )
    except Exception as e:
        print(f"[Notification Error] {e}")


def notify_new_message(sender: str, content: str):
    """Notify user of new message"""
    # Truncate long messages
    if len(content) > 50:
        content = content[:47] + "..."
    
    show_notification(
        title=f"New message from {sender}",
        message=content
    )


def notify_private_message(sender: str, content: str):
    """Notify user of private message"""
    if len(content) > 50:
        content = content[:47] + "..."
    
    show_notification(
        title=f"Private message from {sender}",
        message=content
    )


def notify_user_joined(nickname: str, room: str):
    """Notify when user joins room"""
    show_notification(
        title="User Joined",
        message=f"{nickname} joined {room}"
    )


def notify_user_left(nickname: str, room: str):
    """Notify when user leaves room"""
    show_notification(
        title="User Left",
        message=f"{nickname} left {room}"
    )
