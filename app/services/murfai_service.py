"""
Murf.ai Text-to-Speech service.
"""
import time
from typing import Optional

import requests

from app.core.config import settings
from app.core.logging import logger
from app.schemas import TTSResponse

class MurfAIService:
    """Service for handling Murf.ai text-to-speech operations."""
    
    def __init__(self):
        """Initialize Murf.ai service with API key."""
        if not settings.MURF_API_KEY:
            logger.error("Murf.ai API key not configured")
            raise ValueError("MURF_API_KEY is required")
        
        self.api_key = settings.MURF_API_KEY
        self.endpoint = settings.MURF_ENDPOINT
        self.voice_id = settings.MURF_VOICE_ID
        self.style = settings.MURF_STYLE
        
        logger.info("Murf.ai service initialized successfully")
    
    async def synthesize_speech(self, text: str, voice_id: Optional[str] = None) -> TTSResponse:
        """
        Convert text to speech using Murf.ai.
        
        Args:
            text: Text to convert to speech
            voice_id: Optional voice ID (uses default if not provided)
            
        Returns:
            TTSResponse with audio URL and metadata
            
        Raises:
            Exception: If synthesis fails
        """
        start_time = time.time()
        logger.info(f"Synthesizing speech for text: {len(text)} characters")
        
        try:
            # Prepare request
            headers = {
                "api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            body = {
                "voiceId": voice_id or self.voice_id,
                "text": text,
                "style": self.style
            }
            
            # Make API request
            response = requests.post(
                self.endpoint,
                headers=headers,
                json=body,
                timeout=settings.MURF_TIMEOUT
            )
            
            # Check response status
            response.raise_for_status()
            response_data = response.json()
            
            # Extract audio URL
            audio_url = response_data.get("audioFile")
            if not audio_url:
                logger.error(f"No audioFile in Murf response: {response_data}")
                raise Exception("Audio URL not found in Murf.ai response")
            
            processing_time = time.time() - start_time
            
            logger.info(
                f"Speech synthesis successful: {audio_url}, "
                f"{processing_time:.2f}s processing time"
            )
            
            return TTSResponse(
                success=True,
                audio_url=audio_url,
                voice_id=voice_id or self.voice_id,
                processing_time=processing_time
            )
            
        except requests.exceptions.RequestException as e:
            processing_time = time.time() - start_time
            logger.error(f"Murf.ai request error after {processing_time:.2f}s: {str(e)}")
            raise Exception(f"Murf.ai API request failed: {str(e)}")
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Speech synthesis error after {processing_time:.2f}s: {str(e)}")
            raise Exception(f"Failed to synthesize speech: {str(e)}")
    
    def validate_text(self, text: str) -> bool:
        """
        Validate text for speech synthesis.
        
        Args:
            text: Text to validate
            
        Returns:
            True if text is valid
        """
        if not text or text.strip() == "":
            logger.error("Empty text for synthesis")
            return False
        
        if len(text) > 3000:  # Murf.ai character limit
            logger.error(f"Text too long for synthesis: {len(text)} characters")
            return False
        
        logger.debug("Text validation passed for synthesis")
        return True
    
    def get_available_voices(self) -> list:
        """Get list of available voice IDs."""
        return [
            "en-US-natalie",    # Default conversational voice
            "en-US-adam",       # Male voice
            "en-US-sarah",      # Female voice
            "en-GB-emma",       # British female
            "en-AU-olivia"      # Australian female
        ]
    
    def get_available_styles(self) -> list:
        """Get list of available speaking styles."""
        return [
            "conversational",   # Default natural style
            "professional",     # Business style
            "friendly",         # Warm and approachable
            "excited",          # Energetic style
            "calm"             # Soothing style
        ]

# Global service instance
murfai_service = MurfAIService()
