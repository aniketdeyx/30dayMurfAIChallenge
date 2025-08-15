"""
API route handlers for voice chat endpoints.
"""
import time
from pathlib import Path
from typing import Dict, Any

from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.logging import logger
from app.schemas import VoiceChatResponse, HealthResponse, ErrorResponse
from app.services import (
    assemblyai_service,
    gemini_service,
    murfai_service,
    session_manager
)

class VoiceChatHandler:
    """Handler for voice chat operations."""
    
    @staticmethod
    async def health_check() -> HealthResponse:
        """
        Health check endpoint.
        
        Returns:
            HealthResponse with system status
        """
        logger.info("Health check requested")
        
        # Validate API keys
        key_validation = settings.validate_api_keys()
        
        return HealthResponse(
            status="healthy" if key_validation["valid"] else "degraded",
            message="MurfAI Voice Agent is running" if key_validation["valid"] 
                   else f"Missing API keys: {', '.join(key_validation['missing_keys'])}",
            version=settings.VERSION
        )
    
    @staticmethod
    async def serve_frontend() -> FileResponse:
        """
        Serve the main frontend application.
        
        Returns:
            FileResponse with index.html
        """
        return FileResponse("static/index.html")
    
    @staticmethod
    async def process_voice_chat(session_id: str, audio_file: UploadFile) -> VoiceChatResponse:
        """
        Process complete voice chat interaction.
        
        Args:
            session_id: Session identifier
            audio_file: Uploaded audio file
            
        Returns:
            VoiceChatResponse with complete interaction results
            
        Raises:
            HTTPException: If any step in the process fails
        """
        total_start_time = time.time()
        logger.info(f"Processing voice chat for session: {session_id}")
        
        try:
            # Validate audio file
            if not audio_file.filename:
                raise HTTPException(status_code=400, detail="No audio file provided")
            
            # Create session if it doesn't exist
            if not session_manager.get_session(session_id):
                session_manager.create_session(session_id)
                logger.info(f"Created new session: {session_id}")
            
            # Save uploaded file
            file_path = settings.UPLOADS_DIR / f"{session_id}_{int(time.time())}.webm"
            
            try:
                content = await audio_file.read()
                with open(file_path, "wb") as f:
                    f.write(content)
                
                logger.debug(f"Audio file saved: {file_path}")
                
            except Exception as e:
                logger.error(f"Failed to save audio file: {str(e)}")
                raise HTTPException(status_code=500, detail="Failed to save audio file")
            
            # Step 1: Transcribe audio
            try:
                transcription_result = await assemblyai_service.transcribe_audio(file_path)
                if not transcription_result.success:
                    raise HTTPException(status_code=500, detail="Transcription failed")
                
                transcription_time = transcription_result.processing_time
                user_text = transcription_result.transcription
                
                logger.info(f"Transcription successful: {user_text[:100]}...")
                
            except Exception as e:
                logger.error(f"Transcription error: {str(e)}")
                raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
            
            # Step 2: Generate LLM response
            try:
                # Get conversation history
                chat_history = session_manager.get_session(session_id) or []
                
                # Generate response
                llm_result = await gemini_service.generate_response(user_text, chat_history)
                if not llm_result.success:
                    raise HTTPException(status_code=500, detail="LLM processing failed")
                
                llm_time = llm_result.processing_time
                ai_response = llm_result.response
                
                logger.info(f"LLM response generated: {ai_response[:100]}...")
                
            except Exception as e:
                logger.error(f"LLM generation error: {str(e)}")
                raise HTTPException(status_code=500, detail=f"AI response generation failed: {str(e)}")
            
            # Step 3: Convert response to speech
            try:
                tts_result = await murfai_service.synthesize_speech(ai_response)
                if not tts_result.success:
                    raise HTTPException(status_code=500, detail="Text-to-speech failed")
                
                tts_time = tts_result.processing_time
                audio_url = tts_result.audio_url
                
                logger.info(f"TTS synthesis successful: {audio_url}")
                
            except Exception as e:
                logger.error(f"TTS synthesis error: {str(e)}")
                raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {str(e)}")
            
            # Step 4: Save conversation to session
            session_manager.add_message(session_id, "user", user_text)
            session_manager.add_message(session_id, "assistant", ai_response)
            
            # Calculate total processing time
            total_time = time.time() - total_start_time
            
            logger.info(
                f"Voice chat processing complete for session {session_id}: "
                f"Total: {total_time:.2f}s (STT: {transcription_time:.2f}s, "
                f"LLM: {llm_time:.2f}s, TTS: {tts_time:.2f}s)"
            )
            
            return VoiceChatResponse(
                success=True,
                session_id=session_id,
                transcription=user_text,
                llm_response=ai_response,
                audio_file=audio_url,
                transcription_time=transcription_time,
                llm_time=llm_time,
                tts_time=tts_time,
                total_time=total_time,
                confidence=transcription_result.confidence,
                language=transcription_result.language,
                voice_id=tts_result.voice_id
            )
            
        except HTTPException:
            # Re-raise HTTP exceptions as-is
            raise
        except Exception as e:
            # Handle unexpected errors
            total_time = time.time() - total_start_time
            logger.error(f"Unexpected error in voice chat processing after {total_time:.2f}s: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
        
        finally:
            # Clean up uploaded file
            try:
                if 'file_path' in locals() and file_path.exists():
                    file_path.unlink()
                    logger.debug(f"Cleaned up audio file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to clean up audio file: {str(e)}")

# Global handler instance
voice_chat_handler = VoiceChatHandler()
