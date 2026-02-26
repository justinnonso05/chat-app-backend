from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.connection_manager import manager
import json

app = FastAPI(
    title="PWA Local File Share & Chat Signaling Server",
    description="Layer 1: The Matchmaker switchboard for WebRTC.",
    version="2.0"
)

# Crucial to allow browsers on the local network to hit this server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Signaling server routing online."}

@app.get("/room/{room_id}")
def get_room_status(room_id: str):
    connections = len(manager.active_connections.get(room_id, []))
    return {
        "room_id": room_id,
        "connections": connections,
        "is_full": connections >= 3
    }

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    # Attempt to join the room
    is_connected = await manager.connect(websocket, room_id)
    if not is_connected:
        return # Rejected natively because room is full

    try:
        while True:
            # Receive WebRTC tokens (SDP offers, ICE candidates) from frontend
            data = await websocket.receive_text()
            # Immediately route payload to the other peers in the same room ID
            await manager.broadcast(data, room_id, sender=websocket)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, room_id)
        # Notify remaining peers that someone dropped
        leave_msg = json.dumps({"type": "peer_left"})
        await manager.broadcast(leave_msg, room_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
