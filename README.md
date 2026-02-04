# 🔐 Anonymous Chat Socket

Aplikasi desktop chat real-time yang memungkinkan pengguna berkomunikasi secara anonim tanpa perlu registrasi.

## ✨ Features

- **Anonymous Identity** - Chat tanpa registrasi, cukup pakai nickname
- **Multiple Chat Rooms** - Buat atau gabung ke berbagai room chat
- **Room Password Protection** - Proteksi room dengan password
- **Private Messages** - Kirim pesan langsung antar pengguna
- **File Sharing** - Berbagi gambar dan dokumen (max 5MB)
- **Typing Indicator** - Notifikasi saat ada yang mengetik
- **Reply to Message** - Balas pesan dengan referensi
- **Emoji Picker** - Pilihan emoji untuk chat
- **Desktop Notifications** - Notifikasi pesan baru
- **Online Users List** - Daftar pengguna online
- **Dark Theme** - Tampilan modern tema gelap

## 🛠️ Tech Stack

- Python 3.10+
- WebSocket (websockets library)
- CustomTkinter (GUI)
- Pillow (Image processing)
- Plyer (Desktop notifications)

## 📦 Installation

1. Clone repository:

```bash
git clone https://github.com/RenzIP/Anonymous-chat-socket.git
cd Anonymous-chat-socket
```

2. Buat virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## 🚀 Usage

1. Jalankan server:

```bash
python -m server.main
```

2. Jalankan client (di terminal terpisah):

```bash
python -m client.main
```

3. Masukkan nickname dan klik "Connect to Chat"

## 📁 Project Structure

```
Anonymous-chat-socket/
├── server/
│   ├── main.py          # Server entry point
│   ├── handlers.py      # Message handlers
│   ├── room_manager.py  # Room & user management
│   └── models.py        # Data models
├── client/
│   ├── main.py          # Client entry point
│   ├── websocket_client.py
│   ├── screens/
│   │   ├── login_screen.py
│   │   ├── lobby_screen.py
│   │   └── chat_screen.py
│   ├── components/
│   │   └── message_bubble.py
│   └── utils/
│       ├── notifications.py
│       └── file_handler.py
├── config.py            # Configuration
└── requirements.txt     # Dependencies
```

## ⚙️ Configuration

Edit `config.py` untuk mengubah:

- Server host & port (default: localhost:8765)
- Max file size (default: 5MB)
- Theme settings

## 📝 License

MIT License

---

Made with ❤️ using Python
