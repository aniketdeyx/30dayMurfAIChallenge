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
import google.generativeai as genai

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

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Warning: GEMINI_API_KEY not found in environment variables")

# --- MODELS ---
class TextInput(BaseModel):
    text: str

class LLMQueryInput(BaseModel):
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

    # Limit text length for TTS (Murf.ai might have character limits)
    MAX_TTS_LENGTH = 1000
    if len(text) > MAX_TTS_LENGTH:
        text = text[:MAX_TTS_LENGTH] + "..."
        print(f"⚠️ Text truncated to {MAX_TTS_LENGTH} characters for TTS")

    headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    body = {"voiceId": "en-US-natalie", "text": text}
    
    print(f"🔊 Making Murf.ai API call with text length: {len(text)} chars")
    print(f"📝 Text preview: '{text[:100]}{'...' if len(text) > 100 else ''}'")
    
    try:
        response = requests.post(MURF_ENDPOINT, headers=headers, json=body, timeout=30)
        
        print(f"📊 Murf.ai API response status: {response.status_code}")
        
        if response.status_code != 200:
            try:
                error_detail = response.json()
                print(f"❌ Murf.ai API error response: {error_detail}")
            except:
                error_detail = response.text
                print(f"❌ Murf.ai API error text: {error_detail}")
            raise HTTPException(status_code=response.status_code, detail=f"Murf API error: {error_detail}")
        
        response_data = response.json()
        audio_url = response_data.get("audioFile")
        
        if not audio_url:
            print(f"❌ No audioFile in Murf response: {response_data}")
            raise HTTPException(status_code=500, detail="Audio URL not found in Murf response.")
        
        print(f"✅ Murf.ai audio URL received: {audio_url[:50]}...")
        return audio_url
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Murf.ai request error: {e}")
        raise HTTPException(status_code=500, detail=f"Murf API request failed: {str(e)}")
    except Exception as e:
        print(f"❌ Unexpected Murf.ai error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Murf API error: {str(e)}")

def query_gemini_api(text):
    """Queries Google Gemini API with the provided text."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured.")
    
    try:
        # Initialize the Gemini model
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        # Optimize prompt for voice conversation - request concise responses
        optimized_prompt = f"""Please provide a clear, concise response to this question in 2-3 sentences maximum, as this will be converted to speech: 

{text}

Keep your answer conversational and brief while being helpful."""
        
        # Generate content
        response = model.generate_content(optimized_prompt)
        
        if not response.text:
            raise HTTPException(status_code=500, detail="No response generated from Gemini API.")
        
        # Ensure the response isn't too long for TTS
        response_text = response.text.strip()
        if len(response_text) > 800:
            # Try to find a good breaking point
            sentences = response_text.split('. ')
            truncated = '. '.join(sentences[:2]) + '.'
            response_text = truncated if len(truncated) <= 800 else response_text[:800] + "..."
        
        return response_text
    
    except Exception as e:
        print(f"Error querying Gemini API: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to query Gemini API: {str(e)}")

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

@app.post("/llm/query")
async def llm_query_audio_endpoint(audio_file: UploadFile = File(...)):
    """
    Voice-to-Voice AI conversation endpoint:
    1. Accept audio input
    2. Transcribe audio to text using AssemblyAI
    3. Send text to Gemini LLM API
    4. Generate audio response using Murf.ai
    5. Return audio file for playback
    """
    print("🚀 LLM Query (Voice-to-Voice) endpoint hit!")
    temp_filename = f"temp_{uuid.uuid4()}.webm"
    temp_file_path = UPLOADS_DIR / temp_filename
    
    try:
        # 1. Save the uploaded audio file temporarily
        with open(temp_file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        print(f"✅ Audio saved temporarily to {temp_file_path}")

        # 2. Transcribe the audio to text using AssemblyAI
        print("🎤 Transcribing audio...")
        transcribed_text = transcribe_audio(temp_file_path)
        if not transcribed_text:
            print("⚠️ Transcription returned no text.")
            raise HTTPException(status_code=400, detail="Could not understand audio, please try again.")
        print(f"📝 Transcription result: '{transcribed_text}'")

        # 3. Send transcribed text to Gemini LLM API
        print("🤖 Querying Gemini LLM...")
        llm_response = query_gemini_api(transcribed_text)
        print(f"💭 LLM Response: '{llm_response[:100]}...'")

        # 4. Generate audio from LLM response using Murf.ai
        print("🔊 Generating Murf.ai voice response...")
        murf_audio_url = generate_murf_audio(llm_response)
        print(f"🔗 Murf.ai audio URL: {murf_audio_url}")

        return {
            "success": True,
            "transcription": transcribed_text,
            "llm_response": llm_response,
            "audioFile": murf_audio_url
        }

    except HTTPException as e:
        # Re-raise known HTTP exceptions
        raise e
    except Exception as e:
        print(f"❌ Unexpected error in /llm/query: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
    finally:
        # 5. Clean up the temporary file
        if temp_file_path.exists():
            temp_file_path.unlink()
            print(f"🧹 Cleaned up temporary file: {temp_file_path}")
