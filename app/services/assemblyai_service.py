"""
AssemblyAI Speech-to-Text service.
"""
import time
from pathlib import Path
from typing import Optional, Dict, Any

import assemblyai as aai

from app.core.config import settings
from app.core.logging import logger
from app.schemas import TranscriptionResponse

class AssemblyAIService:
    """Service for handling AssemblyAI speech-to-text operations."""
    
    def __init__(self):
        """Initialize AssemblyAI service with API key."""
        if not settings.ASSEMBLYAI_API_KEY:
            logger.error("AssemblyAI API key not configured")
            raise ValueError("ASSEMBLYAI_API_KEY is required")
        
        aai.settings.api_key = settings.ASSEMBLYAI_API_KEY
        logger.info("AssemblyAI service initialized successfully")
    
    async def transcribe_audio(self, file_path: Path) -> TranscriptionResponse:
        """
        Transcribe audio file to text.
        
        Args:
            file_path: Path to the audio file to transcribe
            
        Returns:
            TranscriptionResponse with transcription results
            
        Raises:
            Exception: If transcription fails
        """
        start_time = time.time()
        logger.info(f"Starting transcription for file: {file_path}")
        
        try:
            # Configure transcription settings
            config = aai.TranscriptionConfig(
                language_detection=True,
                punctuate=True,
                format_text=True
            )
            
            # Create transcriber and process audio
            transcriber = aai.Transcriber()
            transcript = transcriber.transcribe(str(file_path), config=config)
            
            # Check for transcription errors
            if transcript.status == aai.TranscriptStatus.error:
                logger.error(f"AssemblyAI transcription failed: {transcript.error}")
                raise Exception(f"Transcription failed: {transcript.error}")
            
            # Validate transcript text
            if not transcript.text or transcript.text.strip() == "":
                logger.warning("Empty transcription result")
                raise Exception("Could not understand audio, please try again")
            
            processing_time = time.time() - start_time
            
            logger.info(
                f"Transcription successful: {len(transcript.text)} characters, "
                f"{processing_time:.2f}s processing time"
            )
            
            return TranscriptionResponse(
                success=True,
                transcription=transcript.text.strip(),
                confidence=getattr(transcript, 'confidence', None),
                language=getattr(transcript, 'language_code', None),
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Transcription error after {processing_time:.2f}s: {str(e)}")
            raise Exception(f"Failed to transcribe audio: {str(e)}")
    
    def get_supported_formats(self) -> list:
        """Get list of supported audio formats."""
        return ["webm", "wav", "mp3", "m4a", "flac", "ogg"]
    
    def validate_audio_file(self, file_path: Path) -> bool:
        """
        Validate if audio file is supported.
        
        Args:
            file_path: Path to the audio file
            
        Returns:
            True if file is valid and supported
        """
        if not file_path.exists():
            logger.error(f"Audio file does not exist: {file_path}")
            return False
        
        if file_path.stat().st_size == 0:
            logger.error(f"Audio file is empty: {file_path}")
            return False
        
        # Check file extension
        file_extension = file_path.suffix.lower().lstrip('.')
        supported_formats = self.get_supported_formats()
        
        if file_extension not in supported_formats:
            logger.error(f"Unsupported audio format: {file_extension}")
            return False
        
        logger.debug(f"Audio file validation passed: {file_path}")
        return True

# Global service instance
assemblyai_service = AssemblyAIService()
