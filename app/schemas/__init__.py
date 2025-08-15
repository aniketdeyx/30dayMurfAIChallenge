"""
Pydantic schemas for request and response models.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- Request Models ---

class TextInput(BaseModel):
    """Schema for text input requests."""
    text: str = Field(..., min_length=1, max_length=5000, description="Text to process")

class VoiceProcessingRequest(BaseModel):
    """Schema for voice processing requests (internal use)."""
    session_id: str = Field(..., description="Unique session identifier")
    audio_file_path: str = Field(..., description="Path to the uploaded audio file")

# --- Response Models ---

class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str = Field(..., description="Health status")
    message: str = Field(..., description="Health message")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    version: str = Field(..., description="Application version")

class TranscriptionResponse(BaseModel):
    """Schema for transcription response."""
    success: bool = Field(..., description="Whether transcription was successful")
    transcription: str = Field(..., description="Transcribed text from audio")
    confidence: Optional[float] = Field(None, description="Confidence score of transcription")
    language: Optional[str] = Field(None, description="Detected language")
    processing_time: float = Field(..., description="Time taken for transcription in seconds")

class LLMResponse(BaseModel):
    """Schema for LLM response."""
    success: bool = Field(..., description="Whether LLM processing was successful")
    response: str = Field(..., description="Generated response from LLM")
    tokens_used: Optional[int] = Field(None, description="Number of tokens used")
    processing_time: float = Field(..., description="Time taken for LLM processing in seconds")

class TTSResponse(BaseModel):
    """Schema for text-to-speech response."""
    success: bool = Field(..., description="Whether TTS was successful")
    audio_url: str = Field(..., description="URL to the generated audio file")
    voice_id: str = Field(..., description="Voice ID used for synthesis")
    processing_time: float = Field(..., description="Time taken for TTS in seconds")

class ConversationMessage(BaseModel):
    """Schema for a conversation message."""
    role: str = Field(..., description="Message role (user or assistant)")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.now, description="Message timestamp")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")

class VoiceChatResponse(BaseModel):
    """Schema for complete voice chat response."""
    success: bool = Field(..., description="Whether the entire process was successful")
    session_id: str = Field(..., description="Session identifier")
    transcription: str = Field(..., description="Transcribed user input")
    llm_response: str = Field(..., description="AI generated response")
    audio_file: str = Field(..., description="URL to the AI response audio")
    
    # Processing details
    transcription_time: float = Field(..., description="Time taken for speech-to-text")
    llm_time: float = Field(..., description="Time taken for LLM processing") 
    tts_time: float = Field(..., description="Time taken for text-to-speech")
    total_time: float = Field(..., description="Total processing time")
    
    # Optional metadata
    confidence: Optional[float] = Field(None, description="Transcription confidence")
    language: Optional[str] = Field(None, description="Detected language")
    voice_id: Optional[str] = Field(None, description="TTS voice used")

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    success: bool = Field(default=False, description="Always false for errors")
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Detailed error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")

class SessionInfo(BaseModel):
    """Schema for session information."""
    session_id: str = Field(..., description="Unique session identifier")
    created_at: datetime = Field(..., description="Session creation timestamp")
    message_count: int = Field(..., description="Number of messages in session")
    last_activity: datetime = Field(..., description="Last activity timestamp")

class ChatHistory(BaseModel):
    """Schema for chat history."""
    session_id: str = Field(..., description="Session identifier")
    messages: List[ConversationMessage] = Field(..., description="List of conversation messages")
    session_info: SessionInfo = Field(..., description="Session metadata")
