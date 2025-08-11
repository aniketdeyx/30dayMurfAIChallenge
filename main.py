from fastapi import FastAPI, HTTPException, UploadFile, File, Path as FastApiPath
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
from typing import Dict, List

load_dotenv()

app = FastAPI()

# --- CORS MIDDLEWARE ---
# Allows the frontend to communicate with this backend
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
# Serve the static frontend files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")


# --- API KEYS AND CONFIGURATION ---
MURF_API_KEY = os.getenv("MURF_API_KEY")
MURF_ENDPOINT = "https://api.murf.ai/v1/speech/generate"
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure AssemblyAI
if ASSEMBLYAI_API_KEY:
    aai.settings.api_key = ASSEMBLYAI_API_KEY
else:
    print("⚠️ Warning: ASSEMBLYAI_API_KEY not found in environment variables. Transcription will fail.")

# Configure Google Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("⚠️ Warning: GEMINI_API_KEY not found in environment variables. LLM queries will fail.")


# --- CHAT HISTORY DATASTORE ---
# A simple in-memory dictionary to store chat histories by session ID.
# In a production environment, you would replace this with a database like Redis or a persistent DB.
chat_sessions: Dict[str, List[Dict[str, any]]] = {}


# --- Pydantic Models ---
class TextInput(BaseModel):
    text: str

# --- HELPER FUNCTIONS ---

def transcribe_audio(file_path: Path) -> str:
    """Transcribes audio from a file path using AssemblyAI."""
    if not ASSEMBLYAI_API_KEY:
        raise HTTPException(status_code=500, detail="AssemblyAI API key not configured.")
    
    try:
        transcriber = aai.Transcriber()
        config = aai.TranscriptionConfig(language_detection=True)
        transcript = transcriber.transcribe(str(file_path), config=config)

        if transcript.status == aai.TranscriptStatus.error:
            raise HTTPException(status_code=500, detail=f"Transcription failed: {transcript.error}")
        
        if not transcript.text:
            raise HTTPException(status_code=400, detail="Could not understand audio, please try again.")

        return transcript.text
    except Exception as e:
        print(f"❌ Error during transcription: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to transcribe audio: {str(e)}")


def generate_murf_audio(text: str) -> str:
    """Generates audio from text using Murf.ai and returns the audio URL."""
    if not MURF_API_KEY:
        raise HTTPException(status_code=500, detail="MURF_API_KEY not configured.")

    headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    # Using a high-quality, conversational voice from Murf.ai
    body = {"voiceId": "en-US-natalie", "text": text, "style": "conversational"}
    
    print(f"🔊 Making Murf.ai API call with text length: {len(text)} chars")
    
    try:
        response = requests.post(MURF_ENDPOINT, headers=headers, json=body, timeout=45)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)
        
        response_data = response.json()
        audio_url = response_data.get("audioFile")
        
        if not audio_url:
            print(f"❌ No audioFile in Murf response: {response_data}")
            raise HTTPException(status_code=500, detail="Audio URL not found in Murf response.")
        
        print(f"✅ Murf.ai audio URL received.")
        return audio_url
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Murf.ai request error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Murf API request failed: {str(e)}")


def query_gemini_with_history(session_id: str):
    """
    Queries Google Gemini using the chat history for a given session_id.
    """
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured.")
    
    session_history = chat_sessions.get(session_id, [])
    if not session_history:
        raise HTTPException(status_code=404, detail="Chat session not found or is empty.")

    try:
        # Use a model optimized for chat
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        
        # The history is passed directly to the model
        chat = model.start_chat(history=session_history[:-1]) # Exclude the last user message which is the prompt
        
        # The last message in the history is the new prompt
        prompt = session_history[-1]['parts'][0]['text']
        
        # Send the message to the chat
        response = chat.send_message(prompt)
        
        if not response.text:
            raise HTTPException(status_code=500, detail="No response generated from Gemini API.")
        
        return response.text.strip()
    
    except Exception as e:
        print(f"❌ Error querying Gemini API: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to query Gemini API: {str(e)}")


# --- API ENDPOINTS ---

@app.get("/")
async def read_index():
    """Serves the main index.html file for the root URL."""
    return FileResponse('static/index.html')

@app.post("/agent/chat/{session_id}")
async def agent_chat_endpoint(
    session_id: str = FastApiPath(..., description="The unique identifier for the chat session."),
    audio_file: UploadFile = File(...)
):
    """
    Handles the voice-to-voice conversation with chat history.
    1. Receives audio and session_id.
    2. Transcribes audio to text.
    3. Appends user's transcribed text to the session's chat history.
    4. Queries the LLM (Gemini) with the full chat history.
    5. Appends the LLM's text response to the chat history.
    6. Converts the LLM's text response to audio (TTS).
    7. Returns the user's transcription, LLM's response, and the audio URL.
    """
    print(f"🚀 Agent chat endpoint hit for session_id: {session_id}")
    temp_filename = f"temp_{uuid.uuid4()}.webm"
    temp_file_path = UPLOADS_DIR / temp_filename
    
    try:
        # 1. Save the uploaded audio file temporarily
        with open(temp_file_path, "wb") as buffer:
            content = await audio_file.read()
            buffer.write(content)
        print(f"✅ Audio saved to {temp_file_path}")

        # 2. Transcribe the audio to text
        print("🎤 Transcribing audio...")
        transcribed_text = transcribe_audio(temp_file_path)
        print(f"📝 Transcription result: '{transcribed_text}'")

        # 3. Append user message to chat history
        if session_id not in chat_sessions:
            chat_sessions[session_id] = []
        
        # Gemini API expects a specific format for history
        chat_sessions[session_id].append({"role": "user", "parts": [{"text": transcribed_text}]})
        print(f"🗣️ User message added to history for session {session_id}.")

        # 4. Query Gemini LLM with history
        print("🤖 Querying Gemini LLM with history...")
        llm_response = query_gemini_with_history(session_id)
        print(f"💭 LLM Response: '{llm_response}'")

        # 5. Append LLM response to chat history
        chat_sessions[session_id].append({"role": "model", "parts": [{"text": llm_response}]})
        print(f"🤖 AI response added to history for session {session_id}.")

        # 6. Generate audio from LLM response using Murf.ai
        print("🔊 Generating Murf.ai voice response...")
        audio_url = generate_murf_audio(llm_response)
        
        return {
            "success": True,
            "transcription": transcribed_text,
            "llm_response": llm_response,
            "audioFile": audio_url
        }

    except HTTPException as e:
        # If a known error occurs, re-raise it to be sent to the client
        raise e
    except Exception as e:
        print(f"❌ Unexpected error in /agent/chat/{session_id}: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
    finally:
        # 7. Clean up the temporary audio file
        if temp_file_path.exists():
            temp_file_path.unlink()
            print(f"🧹 Cleaned up temporary file: {temp_file_path}")

@app.get("/health")
async def health_check():
    """Simple health check endpoint to confirm the API is running."""
    return {"status": "healthy", "message": "Voice Agent API is running"}
