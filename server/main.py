"""
Anonymous Chat WebSocket Server
"""
import asyncio
import websockets
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SERVER_HOST, SERVER_PORT
from server.handlers import process_message, handle_disconnect


class ChatServer:
    """WebSocket Chat Server"""
    
    def __init__(self, host: str = SERVER_HOST, port: int = SERVER_PORT):
        self.host = host
        self.port = port
        self.connections = set()
    
    async def handler(self, websocket):
        """Handle WebSocket connection"""
        self.connections.add(websocket)
        client_info = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
        print(f"[+] New connection from {client_info}")
        
        try:
            async for message in websocket:
                print(f"[<] Received from {client_info}: {message[:100]}...")
                
                response = await process_message(websocket, message)
                
                if response:
                    await websocket.send(json.dumps(response))
                    print(f"[>] Sent to {client_info}: {response.get('type')}")
        
        except websockets.exceptions.ConnectionClosed as e:
            print(f"[-] Connection closed from {client_info}: {e}")
        
        except Exception as e:
            print(f"[!] Error from {client_info}: {e}")
        
        finally:
            self.connections.discard(websocket)
            await handle_disconnect(websocket)
            print(f"[-] Disconnected: {client_info}")
    
    async def start(self):
        """Start the WebSocket server"""
        print(f"""
╔══════════════════════════════════════════════════════════════╗
║           ANONYMOUS CHAT SERVER                              ║
╠══════════════════════════════════════════════════════════════╣
║  WebSocket server running on ws://{self.host}:{self.port}             ║
║  Press Ctrl+C to stop                                        ║
╚══════════════════════════════════════════════════════════════╝
        """)
        
        async with websockets.serve(self.handler, self.host, self.port):
            await asyncio.Future()  # Run forever


def main():
    """Main entry point"""
    server = ChatServer()
    
    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        print("\n[*] Server stopped by user")


if __name__ == "__main__":
    main()
