"""
Core configuration and settings for MurfAI Voice Agent.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings and configuration."""
    
    # API Keys
    ASSEMBLYAI_API_KEY: str = os.getenv("ASSEMBLYAI_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    MURF_API_KEY: str = os.getenv("MURF_API_KEY", "")
    
    # API Endpoints
    MURF_ENDPOINT: str = "https://api.murf.ai/v1/speech/generate"
    
    # Application Settings
    APP_NAME: str = "MurfAI Voice Agent"
    VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Server Settings
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # File Upload Settings
    UPLOADS_DIR: Path = Path("uploads")
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_AUDIO_TYPES: set = {"audio/webm", "audio/wav", "audio/mp3", "audio/m4a"}
    
    # Audio Processing Settings
    MURF_VOICE_ID: str = os.getenv("MURF_VOICE_ID", "en-US-natalie")
    MURF_STYLE: str = os.getenv("MURF_STYLE", "conversational")
    
    # Request Timeouts
    ASSEMBLYAI_TIMEOUT: int = 60
    GEMINI_TIMEOUT: int = 30
    MURF_TIMEOUT: int = 45
    
    def __init__(self):
        """Initialize settings and create necessary directories."""
        self.UPLOADS_DIR.mkdir(exist_ok=True)
    
    def validate_api_keys(self) -> dict:
        """Validate that all required API keys are present."""
        missing_keys = []
        
        if not self.ASSEMBLYAI_API_KEY:
            missing_keys.append("ASSEMBLYAI_API_KEY")
        if not self.GEMINI_API_KEY:
            missing_keys.append("GEMINI_API_KEY")
        if not self.MURF_API_KEY:
            missing_keys.append("MURF_API_KEY")
            
        return {
            "valid": len(missing_keys) == 0,
            "missing_keys": missing_keys
        }

# Global settings instance
settings = Settings()
