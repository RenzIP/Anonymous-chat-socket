# Shared configuration for Anon Chat Socket

# Server Configuration
SERVER_HOST = "localhost"
SERVER_PORT = 8765
SERVER_URL = f"ws://{SERVER_HOST}:{SERVER_PORT}"

# File Sharing Configuration
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_FILE_TYPES = [
    ".png", ".jpg", ".jpeg", ".gif", ".webp",  # Images
    ".pdf", ".txt", ".doc", ".docx",            # Documents
    ".zip", ".rar"                               # Archives
]

# UI Configuration
THEME_MODE = "dark"  # "dark" or "light"
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

# Chat Configuration
MAX_MESSAGE_LENGTH = 2000
TYPING_TIMEOUT = 3  # seconds
