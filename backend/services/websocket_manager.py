"""
WebSocket Manager for Real-time Communication
Handles WebSocket connections and message broadcasting
"""

import json
import asyncio
from typing import Dict, List, Set, Any
from fastapi import WebSocket
import structlog

logger = structlog.get_logger()

class WebSocketManager:
    def __init__(self):
        # Store active connections by project ID
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Store connection metadata
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
        
    async def connect(self, websocket: WebSocket, project_id: str, user_id: str = None):
        """Accept a WebSocket connection and add it to the project room"""
        await websocket.accept()
        
        if project_id not in self.active_connections:
            self.active_connections[project_id] = set()
        
        self.active_connections[project_id].add(websocket)
        self.connection_metadata[websocket] = {
            "project_id": project_id,
            "user_id": user_id,
            "connected_at": asyncio.get_event_loop().time()
        }
        
        logger.info("WebSocket connected", project_id=project_id, user_id=user_id)
        
        # Send welcome message
        await self.send_to_connection(websocket, {
            "type": "connection_established",
            "data": {
                "project_id": project_id,
                "message": "Connected to project updates"
            }
        })
    
    def disconnect(self, websocket: WebSocket, project_id: str):
        """Remove a WebSocket connection"""
        if project_id in self.active_connections:
            self.active_connections[project_id].discard(websocket)
            
            # Clean up empty project rooms
            if not self.active_connections[project_id]:
                del self.active_connections[project_id]
        
        # Remove metadata
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
        
        logger.info("WebSocket disconnected", project_id=project_id)
    
    async def send_to_connection(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send a message to a specific WebSocket connection"""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error("Failed to send WebSocket message", error=str(e))
    
    async def send_to_project(self, project_id: str, message: Dict[str, Any]):
        """Send a message to all connections in a project"""
        if project_id not in self.active_connections:
            return
        
        # Create a copy of the set to avoid modification during iteration
        connections = self.active_connections[project_id].copy()
        
        for websocket in connections:
            try:
                await self.send_to_connection(websocket, message)
            except Exception as e:
                logger.error("Failed to send message to project", 
                           project_id=project_id, error=str(e))
                # Remove failed connection
                self.disconnect(websocket, project_id)
    
    async def send_to_user(self, user_id: str, message: Dict[str, Any]):
        """Send a message to all connections for a specific user"""
        user_connections = [
            ws for ws, metadata in self.connection_metadata.items()
            if metadata.get("user_id") == user_id
        ]
        
        for websocket in user_connections:
            try:
                await self.send_to_connection(websocket, message)
            except Exception as e:
                logger.error("Failed to send message to user", 
                           user_id=user_id, error=str(e))
    
    async def broadcast_agent_update(self, project_id: str, agent_update: Dict[str, Any]):
        """Broadcast an agent status update"""
        message = {
            "type": "agent_update",
            "data": agent_update,
            "timestamp": asyncio.get_event_loop().time()
        }
        await self.send_to_project(project_id, message)
    
    async def broadcast_preview_update(self, project_id: str, preview_update: Dict[str, Any]):
        """Broadcast a preview status update"""
        message = {
            "type": "preview_update",
            "data": preview_update,
            "timestamp": asyncio.get_event_loop().time()
        }
        await self.send_to_project(project_id, message)
    
    async def broadcast_system_message(self, project_id: str, message: str, level: str = "info"):
        """Broadcast a system message"""
        system_message = {
            "type": "system_message",
            "data": {
                "message": message,
                "level": level,
                "timestamp": asyncio.get_event_loop().time()
            }
        }
        await self.send_to_project(project_id, system_message)
    
    async def broadcast_generation_start(self, project_id: str, prompt: str):
        """Broadcast that generation has started"""
        message = {
            "type": "generation_started",
            "data": {
                "project_id": project_id,
                "prompt": prompt,
                "timestamp": asyncio.get_event_loop().time()
            }
        }
        await self.send_to_project(project_id, message)
    
    async def broadcast_generation_complete(self, project_id: str, results: List[Dict[str, Any]]):
        """Broadcast that generation has completed"""
        message = {
            "type": "generation_complete",
            "data": {
                "project_id": project_id,
                "results": results,
                "timestamp": asyncio.get_event_loop().time()
            }
        }
        await self.send_to_project(project_id, message)
    
    async def broadcast_error(self, project_id: str, error: str, details: str = None):
        """Broadcast an error message"""
        message = {
            "type": "error",
            "data": {
                "error": error,
                "details": details,
                "timestamp": asyncio.get_event_loop().time()
            }
        }
        await self.send_to_project(project_id, message)
    
    def get_connection_count(self, project_id: str = None) -> int:
        """Get the number of active connections"""
        if project_id:
            return len(self.active_connections.get(project_id, set()))
        return sum(len(connections) for connections in self.active_connections.values())
    
    def get_active_projects(self) -> List[str]:
        """Get list of projects with active connections"""
        return list(self.active_connections.keys())
    
    def get_connection_info(self, websocket: WebSocket) -> Dict[str, Any]:
        """Get metadata for a specific connection"""
        return self.connection_metadata.get(websocket, {})
    
    async def cleanup_stale_connections(self):
        """Clean up stale connections (call periodically)"""
        stale_connections = []
        
        for websocket, metadata in self.connection_metadata.items():
            try:
                # Try to ping the connection
                await websocket.ping()
            except Exception:
                # Connection is stale
                stale_connections.append((websocket, metadata))
        
        # Remove stale connections
        for websocket, metadata in stale_connections:
            project_id = metadata.get("project_id")
            if project_id:
                self.disconnect(websocket, project_id)
        
        if stale_connections:
            logger.info("Cleaned up stale connections", count=len(stale_connections))

