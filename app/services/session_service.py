"""
Session management service for conversation tracking.
"""
from datetime import datetime
from typing import Dict, List, Optional
import uuid

from app.core.logging import logger
from app.schemas import ConversationMessage, SessionInfo, ChatHistory

class SessionManager:
    """Service for managing conversation sessions."""
    
    def __init__(self):
        """Initialize session manager with in-memory storage."""
        self._sessions: Dict[str, List[ConversationMessage]] = {}
        self._session_info: Dict[str, SessionInfo] = {}
        logger.info("Session manager initialized")
    
    def create_session(self, session_id: Optional[str] = None) -> str:
        """
        Create a new conversation session.
        
        Args:
            session_id: Optional custom session ID
            
        Returns:
            Session ID string
        """
        if not session_id:
            session_id = str(uuid.uuid4())
        
        current_time = datetime.now()
        
        # Initialize empty message list
        self._sessions[session_id] = []
        
        # Create session info
        self._session_info[session_id] = SessionInfo(
            session_id=session_id,
            created_at=current_time,
            message_count=0,
            last_activity=current_time
        )
        
        logger.info(f"Created new session: {session_id}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[List[ConversationMessage]]:
        """
        Get messages for a session.
        
        Args:
            session_id: Session ID to retrieve
            
        Returns:
            List of conversation messages or None if session doesn't exist
        """
        if session_id not in self._sessions:
            logger.warning(f"Session not found: {session_id}")
            return None
        
        return self._sessions[session_id]
    
    def add_message(self, session_id: str, role: str, content: str, metadata: Optional[dict] = None) -> bool:
        """
        Add a message to a session.
        
        Args:
            session_id: Target session ID
            role: Message role ('user' or 'assistant')
            content: Message content
            metadata: Optional additional metadata
            
        Returns:
            True if message was added successfully
        """
        if session_id not in self._sessions:
            logger.warning(f"Cannot add message to non-existent session: {session_id}")
            return False
        
        message = ConversationMessage(
            role=role,
            content=content,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        self._sessions[session_id].append(message)
        
        # Update session info
        if session_id in self._session_info:
            self._session_info[session_id].message_count = len(self._sessions[session_id])
            self._session_info[session_id].last_activity = datetime.now()
        
        logger.debug(f"Added {role} message to session {session_id}")
        return True
    
    def clear_session(self, session_id: str) -> bool:
        """
        Clear all messages from a session.
        
        Args:
            session_id: Session ID to clear
            
        Returns:
            True if session was cleared successfully
        """
        if session_id not in self._sessions:
            logger.warning(f"Cannot clear non-existent session: {session_id}")
            return False
        
        self._sessions[session_id] = []
        
        # Update session info
        if session_id in self._session_info:
            self._session_info[session_id].message_count = 0
            self._session_info[session_id].last_activity = datetime.now()
        
        logger.info(f"Cleared session: {session_id}")
        return True
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session completely.
        
        Args:
            session_id: Session ID to delete
            
        Returns:
            True if session was deleted successfully
        """
        if session_id not in self._sessions:
            logger.warning(f"Cannot delete non-existent session: {session_id}")
            return False
        
        del self._sessions[session_id]
        if session_id in self._session_info:
            del self._session_info[session_id]
        
        logger.info(f"Deleted session: {session_id}")
        return True
    
    def get_session_info(self, session_id: str) -> Optional[SessionInfo]:
        """
        Get information about a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            SessionInfo object or None if session doesn't exist
        """
        return self._session_info.get(session_id)
    
    def get_chat_history(self, session_id: str) -> Optional[ChatHistory]:
        """
        Get complete chat history for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            ChatHistory object or None if session doesn't exist
        """
        if session_id not in self._sessions:
            return None
        
        session_info = self.get_session_info(session_id)
        if not session_info:
            return None
        
        return ChatHistory(
            session_id=session_id,
            messages=self._sessions[session_id],
            session_info=session_info
        )
    
    def list_active_sessions(self) -> List[str]:
        """
        Get list of all active session IDs.
        
        Returns:
            List of session ID strings
        """
        return list(self._sessions.keys())
    
    def get_session_count(self) -> int:
        """
        Get total number of active sessions.
        
        Returns:
            Number of active sessions
        """
        return len(self._sessions)

# Global session manager instance
session_manager = SessionManager()
