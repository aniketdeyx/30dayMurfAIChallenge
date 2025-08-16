"""
Main application module for MurfAI Voice Agent.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import logger
from app.schemas import VoiceChatResponse, HealthResponse, ErrorResponse
from app.api.voice_chat import voice_chat_handler
from app.api.websocket import websocket_handler

def create_application() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application instance
    """
    # Initialize FastAPI app
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.VERSION,
        description="A sophisticated voice-to-voice AI conversational agent",
        debug=settings.DEBUG
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure this appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Mount static files
    app.mount("/static", StaticFiles(directory="static"), name="static")
    
    # Add exception handler for better error responses
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        logger.error(f"Unhandled exception: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                error="Internal Server Error",
                message="An unexpected error occurred"
            ).dict()
        )
    
    return app

# Create application instance
app = create_application()

# --- ROUTE DEFINITIONS ---

@app.get("/")
async def serve_frontend():
    """Serve the main application frontend."""
    return await voice_chat_handler.serve_frontend()

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for monitoring."""
    return await voice_chat_handler.health_check()

@app.post("/agent/chat/{session_id}", response_model=VoiceChatResponse)
async def process_voice_chat(
    session_id: str,
    audio_file: UploadFile = File(..., description="Audio file containing user's voice input")
):
    """
    Process voice chat interaction.
    
    This endpoint handles the complete voice-to-voice pipeline:
    1. Transcribe uploaded audio to text
    2. Generate AI response using conversation context
    3. Convert AI response to speech
    4. Return all results and audio URL
    
    Args:
        session_id: Unique identifier for the conversation session
        audio_file: Audio file upload (WebM, WAV, MP3, etc.)
        
    Returns:
        VoiceChatResponse with transcription, AI response, and audio URL
    """
    return await voice_chat_handler.process_voice_chat(session_id, audio_file)

# --- WEBSOCKET ENDPOINTS ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication."""
    return await websocket_handler.websocket_endpoint(websocket)

# --- APPLICATION STARTUP ---

@app.on_event("startup")
async def startup_event():
    """Application startup event handler."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.VERSION}")
    
    # Validate API keys on startup
    key_validation = settings.validate_api_keys()
    if not key_validation["valid"]:
        logger.warning(f"Missing API keys: {', '.join(key_validation['missing_keys'])}")
        logger.warning("Some features may not work correctly")
    else:
        logger.info("All API keys validated successfully")
    
    logger.info(f"Application ready on http://{settings.HOST}:{settings.PORT}")

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler."""
    logger.info("Shutting down MurfAI Voice Agent")

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting development server...")
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info" if not settings.DEBUG else "debug"
    )
