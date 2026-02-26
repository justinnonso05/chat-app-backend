from fastapi import WebSocket
from typing import Dict, List

class ConnectionManager:
    def __init__(self):
        # Maps room_id -> list of active WebSocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room_id: str) -> bool:
        if room_id not in self.active_connections:
            self.active_connections[room_id] = []
        
        # PRD Constraint: strictly cap rooms at maximum of 3 active connections
        if len(self.active_connections[room_id]) >= 3:
            # Reject connection with policy violation code
            await websocket.close(code=1008, reason="Room full. Maximum 3 users.")
            return False

        await websocket.accept()
        self.active_connections[room_id].append(websocket)
        return True

    def disconnect(self, websocket: WebSocket, room_id: str):
        if room_id in self.active_connections:
            if websocket in self.active_connections[room_id]:
                self.active_connections[room_id].remove(websocket)
            # Clean up empty rooms
            if not self.active_connections[room_id]:
                del self.active_connections[room_id]

    async def broadcast(self, message: str, room_id: str, sender: WebSocket = None):
        """Broacast signaling data (SDP text string) to everyone in the room except the sender"""
        if room_id in self.active_connections:
            for connection in self.active_connections[room_id]:
                if connection != sender:
                    await connection.send_text(message)

manager = ConnectionManager()
