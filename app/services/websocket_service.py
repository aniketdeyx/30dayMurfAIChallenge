"""
WebSocket service for real-time communication.
"""
import json
from typing import Dict, List, Optional
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect
from app.core.logging import logger

class ConnectionManager:
    """Manages WebSocket connections and broadcasting."""
    
    def __init__(self):
        """Initialize connection manager."""
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_info: Dict[str, dict] = {}
        logger.info("WebSocket connection manager initialized")
    
    async def connect(self, websocket: WebSocket, client_id: str) -> bool:
        """
        Accept new WebSocket connection.
        
        Args:
            websocket: WebSocket connection instance
            client_id: Unique client identifier
            
        Returns:
            True if connection was accepted successfully
        """
        try:
            await websocket.accept()
            self.active_connections[client_id] = websocket
            self.connection_info[client_id] = {
                "connected_at": datetime.now().isoformat(),
                "messages_sent": 0,
                "messages_received": 0
            }
            
            logger.info(f"WebSocket client {client_id} connected. Total connections: {len(self.active_connections)}")
            
            # Send welcome message
            await self.send_personal_message({
                "type": "connection",
                "status": "connected",
                "client_id": client_id,
                "message": f"Welcome! You are connected as {client_id}",
                "timestamp": datetime.now().isoformat(),
                "total_connections": len(self.active_connections)
            }, client_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect WebSocket client {client_id}: {str(e)}")
            return False
    
    def disconnect(self, client_id: str):
        """
        Remove client from active connections.
        
        Args:
            client_id: Client identifier to disconnect
        """
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            
        if client_id in self.connection_info:
            connection_duration = datetime.now() - datetime.fromisoformat(
                self.connection_info[client_id]["connected_at"]
            )
            logger.info(
                f"WebSocket client {client_id} disconnected after {connection_duration}. "
                f"Messages sent: {self.connection_info[client_id]['messages_sent']}, "
                f"received: {self.connection_info[client_id]['messages_received']}"
            )
            del self.connection_info[client_id]
        
        logger.info(f"Total active connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, client_id: str):
        """
        Send message to specific client.
        
        Args:
            message: Message dictionary to send
            client_id: Target client identifier
        """
        if client_id in self.active_connections:
            try:
                websocket = self.active_connections[client_id]
                await websocket.send_text(json.dumps(message))
                
                # Update statistics
                if client_id in self.connection_info:
                    self.connection_info[client_id]["messages_sent"] += 1
                
                logger.debug(f"Message sent to client {client_id}: {message.get('type', 'unknown')}")
                
            except Exception as e:
                logger.error(f"Failed to send message to client {client_id}: {str(e)}")
                # Remove broken connection
                self.disconnect(client_id)
    
    async def broadcast(self, message: dict):
        """
        Broadcast message to all connected clients.
        
        Args:
            message: Message dictionary to broadcast
        """
        if not self.active_connections:
            logger.debug("No active connections for broadcast")
            return
        
        # Add broadcast metadata
        broadcast_message = {
            **message,
            "broadcast": True,
            "total_recipients": len(self.active_connections)
        }
        
        disconnected_clients = []
        
        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(broadcast_message))
                
                # Update statistics
                if client_id in self.connection_info:
                    self.connection_info[client_id]["messages_sent"] += 1
                    
            except Exception as e:
                logger.error(f"Failed to broadcast to client {client_id}: {str(e)}")
                disconnected_clients.append(client_id)
        
        # Clean up broken connections
        for client_id in disconnected_clients:
            self.disconnect(client_id)
        
        logger.info(f"Broadcast sent to {len(self.active_connections)} clients")
    
    def get_connection_stats(self) -> dict:
        """
        Get current connection statistics.
        
        Returns:
            Dictionary with connection statistics
        """
        return {
            "total_connections": len(self.active_connections),
            "client_ids": list(self.active_connections.keys()),
            "connection_details": self.connection_info
        }

class WebSocketService:
    """Service for handling WebSocket operations."""
    
    def __init__(self):
        """Initialize WebSocket service."""
        self.manager = ConnectionManager()
        logger.info("WebSocket service initialized")
    
    async def handle_connection(self, websocket: WebSocket, client_id: str):
        """
        Handle WebSocket connection lifecycle.
        
        Args:
            websocket: WebSocket connection instance
            client_id: Unique client identifier
        """
        # Accept connection
        connected = await self.manager.connect(websocket, client_id)
        if not connected:
            return
        
        try:
            # Message handling loop
            while True:
                # Receive message from client
                data = await websocket.receive_text()
                
                # Update receive statistics
                if client_id in self.manager.connection_info:
                    self.manager.connection_info[client_id]["messages_received"] += 1
                
                logger.info(f"Received from client {client_id}: {data[:100]}...")
                
                # Process the message
                await self.process_message(data, client_id)
                
        except WebSocketDisconnect:
            logger.info(f"Client {client_id} disconnected normally")
        except Exception as e:
            logger.error(f"WebSocket error for client {client_id}: {str(e)}")
        finally:
            self.manager.disconnect(client_id)
    
    async def process_message(self, message: str, client_id: str):
        """
        Process incoming WebSocket message.
        
        Args:
            message: Raw message string from client
            client_id: Client identifier
        """
        try:
            # Try to parse as JSON
            try:
                data = json.loads(message)
                message_type = data.get("type", "message")
            except json.JSONDecodeError:
                # Treat as plain text message
                data = {"type": "text", "content": message}
                message_type = "text"
            
            # Create response based on message type
            if message_type == "ping":
                response = {
                    "type": "pong",
                    "message": "pong",
                    "timestamp": datetime.now().isoformat(),
                    "client_id": client_id
                }
            
            elif message_type == "echo":
                response = {
                    "type": "echo",
                    "original_message": data.get("content", message),
                    "echo_message": f"Echo: {data.get('content', message)}",
                    "timestamp": datetime.now().isoformat(),
                    "client_id": client_id
                }
            
            elif message_type == "broadcast":
                # Broadcast to all clients
                broadcast_message = {
                    "type": "broadcast",
                    "from_client": client_id,
                    "message": data.get("content", message),
                    "timestamp": datetime.now().isoformat()
                }
                await self.manager.broadcast(broadcast_message)
                
                # Send confirmation to sender
                response = {
                    "type": "broadcast_confirmation",
                    "message": f"Broadcast sent to {len(self.manager.active_connections)} clients",
                    "timestamp": datetime.now().isoformat()
                }
            
            elif message_type == "stats":
                response = {
                    "type": "stats",
                    "connection_stats": self.manager.get_connection_stats(),
                    "timestamp": datetime.now().isoformat()
                }
            
            else:
                # Default echo behavior
                response = {
                    "type": "message",
                    "original": message,
                    "echo": f"Server received: {message}",
                    "timestamp": datetime.now().isoformat(),
                    "client_id": client_id,
                    "message_length": len(message)
                }
            
            # Send response back to client
            await self.manager.send_personal_message(response, client_id)
            
        except Exception as e:
            logger.error(f"Error processing message from {client_id}: {str(e)}")
            
            error_response = {
                "type": "error",
                "error": "Message processing failed",
                "details": str(e),
                "timestamp": datetime.now().isoformat()
            }
            await self.manager.send_personal_message(error_response, client_id)

# Global WebSocket service instance
websocket_service = WebSocketService()
