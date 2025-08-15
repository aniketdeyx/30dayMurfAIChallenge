"""
MurfAI Voice Agent - Application Entry Point

A sophisticated voice-to-voice AI conversational agent that transforms 
natural speech into intelligent conversations through cutting-edge AI technologies.

Author: Aniket Dey
Version: 1.0.0
"""

import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import the main application
from app.main import app

if __name__ == "__main__":
    import uvicorn
    from app.core.config import settings
    from app.core.logging import logger
    
    logger.info("🚀 Starting MurfAI Voice Agent...")
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
