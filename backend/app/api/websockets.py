import logging
from typing import List, Dict
from fastapi import WebSocket

logger = logging.getLogger("creator_studio.websockets")

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, channel_key: str = "global"):
        await websocket.accept()
        if channel_key not in self.active_connections:
            self.active_connections[channel_key] = []
        self.active_connections[channel_key].append(websocket)
        logger.info(f"WebSocket client connected to channel '{channel_key}'")

    def disconnect(self, websocket: WebSocket, channel_key: str = "global"):
        if channel_key in self.active_connections:
            if websocket in self.active_connections[channel_key]:
                self.active_connections[channel_key].remove(websocket)
                logger.info(f"WebSocket client disconnected from '{channel_key}'")

    async def broadcast_to_channel(self, channel_key: str, message: dict):
        if channel_key in self.active_connections:
            for connection in self.active_connections[channel_key]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.warning(f"Error broadcasting to client: {e}")

    async def broadcast_global(self, message: dict):
        for channel_key in list(self.active_connections.keys()):
            await self.broadcast_to_channel(channel_key, message)

ws_manager = ConnectionManager()
