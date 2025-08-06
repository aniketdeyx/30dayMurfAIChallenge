from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import requests
from dotenv import load_dotenv
import os
import uuid
from pathlib import Path

load_dotenv()

app = FastAPI()

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
UPLOADS_DIR = Path("uploads")
UPLOADS_DIR.mkdir(exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

MURF_API_KEY = os.getenv("MURF_API_KEY")
MURF_ENDPOINT = "https://api.murf.ai/v1/speech/generate"

class TextInput(BaseModel):
    text: str

@app.post("/generate-audio/")
async def generate_audio(data: TextInput):
    headers = {
        "api-key": f"{MURF_API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "voiceId": "en-US-natalie",
        "text": data.text
    }

    response = requests.post(MURF_ENDPOINT, headers=headers, json=body)

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.json())

    audioFile = response.json().get("audioFile")
    if not audioFile:
        raise HTTPException(status_code=500, detail="Audio URL not found in response.")

    return {"audioFile": audioFile}

@app.post("/upload-audio/")
async def upload_audio(audio_file: UploadFile = File(...)):
    """
    Upload audio file endpoint that saves the file temporarily 
    and returns file information.
    """
    try:
        # Generate unique filename to avoid conflicts
        file_extension = os.path.splitext(audio_file.filename)[1] if audio_file.filename else ".webm"
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = UPLOADS_DIR / unique_filename
        
        # Save the uploaded file
        with open(file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        # Get file size
        file_size = len(content)
        
        # Return file information
        return {
            "success": True,
            "message": "Audio file uploaded successfully",
            "filename": unique_filename,
            "original_filename": audio_file.filename,
            "content_type": audio_file.content_type,
            "size": file_size,
            "size_mb": round(file_size / (1024 * 1024), 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload audio file: {str(e)}")

@app.get("/health")
async def health_check():
    """Simple health check endpoint"""
    return {"status": "healthy", "message": "Voice Agent API is running"}
