"""
WebSocket API endpoints and handlers.
"""
import uuid
from fastapi import WebSocket, WebSocketDisconnect, Query
from app.core.logging import logger
from app.services.websocket_service import websocket_service

class WebSocketHandler:
    """Handler for WebSocket API endpoints."""
    
    @staticmethod
    async def websocket_endpoint(
        websocket: WebSocket, 
        client_id: str = Query(None, description="Optional client identifier")
    ):
        """
        Main WebSocket endpoint for real-time communication.
        
        Args:
            websocket: WebSocket connection instance
            client_id: Optional client identifier (auto-generated if not provided)
        """
        # Generate client ID if not provided
        if not client_id:
            client_id = f"client_{str(uuid.uuid4())[:8]}"
        
        logger.info(f"WebSocket connection attempt from client: {client_id}")
        
        # Handle the connection lifecycle
        await websocket_service.handle_connection(websocket, client_id)
    
    @staticmethod
    def get_connection_stats() -> dict:
        """
        Get current WebSocket connection statistics.
        
        Returns:
            Dictionary with connection statistics
        """
        return websocket_service.manager.get_connection_stats()

# Global WebSocket handler instance
websocket_handler = WebSocketHandler()
