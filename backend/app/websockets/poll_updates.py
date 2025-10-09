from fastapi import WebSocket, WebSocketDisconnect
from typing import List, Dict
import json
import asyncio
import logging

logger = logging.getLogger(__name__)

class PollManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection"""
        # Accept connection without origin check to fix 403 error
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected: {len(self.active_connections)} total connections")
        await websocket.send_json({"type": "connection", "status": "connected"})
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected: {len(self.active_connections)} total connections")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific client"""
        try:
            await websocket.send_text(message)
        except:
            self.disconnect(websocket)
    
    async def broadcast_message(self, message: Dict):
        """Broadcast a message to all connected clients"""
        if not self.active_connections:
            return
        
        message_str = json.dumps(message)
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message_str)
            except:
                disconnected.append(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)
    
    async def broadcast_poll_update(self, poll_id: int, poll_data: Dict):
        """Broadcast poll update to all clients"""
        await self.broadcast_message({
            "type": "poll_update",
            "poll_id": poll_id,
            "data": poll_data
        })
    
    async def broadcast_new_poll(self, poll_data: Dict):
        """Broadcast new poll creation to all clients"""
        await self.broadcast_message({
            "type": "new_poll",
            "data": poll_data
        })
    
    async def broadcast_vote_update(self, poll_id: int, option: str, total_votes: int):
        """Broadcast vote update to all clients"""
        await self.broadcast_message({
            "type": "vote_update",
            "poll_id": poll_id,
            "option": option,
            "total_votes": total_votes
        })
    
    async def send_ping(self):
        """Send ping to all connections to keep them alive"""
        await self.broadcast_message({
            "type": "ping",
            "timestamp": asyncio.get_event_loop().time()
        })

# Global instance
poll_manager = PollManager()