from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
from dotenv import load_dotenv
import os
import uuid
from pathlib import Path
import assemblyai as aai
import traceback

load_dotenv()

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DIRECTORIES AND STATIC FILES ---
UPLOADS_DIR = Path("uploads")
UPLOADS_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- API KEYS AND ENDPOINTS ---
MURF_API_KEY = os.getenv("MURF_API_KEY")
MURF_ENDPOINT = "https://api.murf.ai/v1/speech/generate"

ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
if ASSEMBLYAI_API_KEY:
    aai.settings.api_key = ASSEMBLYAI_API_KEY
else:
    print("Warning: ASSEMBLYAI_API_KEY not found in environment variables")

# --- MODELS ---
class TextInput(BaseModel):
    text: str

# --- HELPER FUNCTIONS ---
def transcribe_audio(file_path):
    """Transcribes audio from a file path using AssemblyAI."""
    if not ASSEMBLYAI_API_KEY:
        raise HTTPException(status_code=500, detail="AssemblyAI API key not configured.")
    
    transcriber = aai.Transcriber()
    config = aai.TranscriptionConfig(language_detection=True)
    transcript = transcriber.transcribe(str(file_path), config=config)

    if transcript.status == aai.TranscriptStatus.error:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {transcript.error}")
    
    return transcript.text

def generate_murf_audio(text):
    """Generates audio from text using Murf.ai."""
    if not MURF_API_KEY:
        raise HTTPException(status_code=500, detail="MURF_API_KEY not configured.")

    headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    body = {"voiceId": "en-US-natalie", "text": text}
    
    response = requests.post(MURF_ENDPOINT, headers=headers, json=body)
    
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.json())
    
    audio_url = response.json().get("audioFile")
    if not audio_url:
        raise HTTPException(status_code=500, detail="Audio URL not found in Murf response.")
        
    return audio_url

# --- API ENDPOINTS ---

@app.get("/")
async def read_index():
    """Serves the main index.html file."""
    return FileResponse('static/index.html')

@app.post("/generate-audio/")
async def generate_audio_endpoint(data: TextInput):
    """Generates audio from text input."""
    try:
        audio_url = generate_murf_audio(data.text)
        return {"audioFile": audio_url}
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error in /generate-audio/: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to generate audio.")

# 👇 NEW ENDPOINT FOR ECHO BOT V2
@app.post("/tts/echo")
async def tts_echo(audio_file: UploadFile = File(...)):
    """
    Accepts audio, transcribes it, generates new audio with a Murf voice,
    and returns the new audio URL.
    """
    print("🚀 TTS/ECHO ENDPOINT HIT!")
    temp_filename = f"temp_{uuid.uuid4()}.webm"
    temp_file_path = UPLOADS_DIR / temp_filename
    
    try:
        # 1. Save the uploaded audio file temporarily
        with open(temp_file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        print(f"✅ Audio saved temporarily to {temp_file_path}")

        # 2. Transcribe the audio to text
        print("🎤 Transcribing audio...")
        transcribed_text = transcribe_audio(temp_file_path)
        if not transcribed_text:
            print("⚠️ Transcription returned no text.")
            raise HTTPException(status_code=400, detail="Could not understand audio, please try again.")
        print(f"📝 Transcription result: '{transcribed_text}'")

        # 3. Generate new audio from the transcribed text
        print("🔊 Generating Murf.ai voice...")
        murf_audio_url = generate_murf_audio(transcribed_text)
        print(f"🔗 Murf.ai audio URL: {murf_audio_url}")

        return {"audioUrl": murf_audio_url}

    except HTTPException as e:
        # Re-raise known HTTP exceptions
        raise e
    except Exception as e:
        print(f"❌ Unexpected error in /tts/echo: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
    finally:
        # 4. Clean up the temporary file
        if temp_file_path.exists():
            temp_file_path.unlink()
            print(f"🧹 Cleaned up temporary file: {temp_file_path}")

@app.post("/transcribe/file")
async def transcribe_audio_file(audio_file: UploadFile = File(...)):
    """
    (Original endpoint) Transcribe audio file using AssemblyAI.
    """
    print("🚀 (Original) TRANSCRIBE ENDPOINT HIT!")
    temp_filename = f"temp_{uuid.uuid4()}.webm"
    temp_file_path = UPLOADS_DIR / temp_filename
    
    try:
        with open(temp_file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        
        transcribed_text = transcribe_audio(temp_file_path)
        
        return {
            "success": True,
            "transcript": transcribed_text,
            "word_count": len(transcribed_text.split())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path.exists():
            temp_file_path.unlink()

@app.get("/health")
async def health_check():
    """Simple health check endpoint"""
    return {"status": "healthy", "message": "Voice Agent API is running"}
