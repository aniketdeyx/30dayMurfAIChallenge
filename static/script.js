// 🤖 AI Voice Conversation - Frontend Logic

// --- DOM ELEMENT REFERENCES ---
const startBtn = document.getElementById("start-recording");
const stopBtn = document.getElementById("stop-recording");
const responseAudioPlayer = document.getElementById("echo-audio");
const uploadStatus = document.getElementById("upload-status");
const conversationContainer = document.getElementById("transcription-container");
const conversationText = document.getElementById("transcription-text");
const conversationDetails = document.getElementById("transcription-details");

// --- STATE VARIABLES ---
let mediaRecorder;
let audioChunks = [];
let sessionId = null; // Will hold the unique ID for the conversation session
let isRecording = false; // Track recording state

// --- HELPER FUNCTIONS ---

/**
 * Displays a status message to the user.
 * @param {string} message The message to display.
 * @param {'info' | 'success' | 'error'} type The type of message for styling.
 */
function showStatus(message, type = 'info') {
  if (window.statusTimeout) clearTimeout(window.statusTimeout);
  
  uploadStatus.textContent = message;
  uploadStatus.className = `status-message show ${type}`;
  
  // Hide the message after 5 seconds, unless it's a recording message
  if (type !== 'info' || !message.includes('Recording')) {
    window.statusTimeout = setTimeout(() => {
      uploadStatus.className = 'status-message';
    }, 5000);
  }
}

/**
 * Resets the conversation UI to its initial state.
 */
function resetConversationUI() {
    conversationText.innerHTML = '<div class="empty">Click "Start Recording" and ask the AI anything...</div>';
    conversationDetails.innerHTML = '';
}

/**
 * Initializes the session by getting the session ID from the URL or creating a new one.
 */
function initializeSession() {
  const urlParams = new URLSearchParams(window.location.search);
  let currentSessionId = urlParams.get('session_id');

  if (!currentSessionId) {
    currentSessionId = crypto.randomUUID();
    const newUrl = `${window.location.pathname}?session_id=${currentSessionId}`;
    window.history.pushState({ path: newUrl }, '', newUrl);
    console.log(`✨ New session created: ${currentSessionId}`);
  } else {
    console.log(`👍 Resuming session: ${currentSessionId}`);
  }
  
  sessionId = currentSessionId;
}


// --- CORE LOGIC ---

/**
 * Handles the end-to-end voice conversation with the AI agent.
 * Sends recorded audio to the backend for transcription, AI processing, and voice response.
 * @param {Blob} audioBlob The recorded audio blob.
 */
async function getAIResponse(audioBlob) {
  showStatus('🤖 Processing your voice with AI...', 'info');
  conversationText.innerHTML = '<div class="loading">Transcribing and thinking...</div>';
  conversationDetails.innerHTML = '';
  responseAudioPlayer.style.display = 'none';

  const formData = new FormData();
  formData.append('audio_file', audioBlob, 'recording.webm');

  try {
    const response = await fetch(`/agent/chat/${sessionId}`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || `Server error: ${response.status}`);
    }

    const result = await response.json();

    if (result.success && result.audioFile) {
      showStatus('🎯 AI response ready!', 'success');
      
      conversationText.innerHTML = `
        <div style="margin-bottom: 15px; padding-bottom: 10px; border-bottom: 1px solid #eee;">
          <strong>You said:</strong> "${result.transcription}"
        </div>
        <div>
          <strong>AI responds:</strong> "${result.llm_response}"
        </div>
      `;
      
      conversationDetails.innerHTML = `
        <div class="transcription-detail">
          <span class="icon">🎤</span> Transcribed → <span class="icon">🤖</span> Processed → <span class="icon">🔊</span> Spoken
        </div>
      `;
      
      responseAudioPlayer.src = result.audioFile;
      responseAudioPlayer.style.display = 'block';
      await responseAudioPlayer.play();
      
    } else {
      throw new Error('Invalid response from AI service.');
    }

  } catch (error) {
    showStatus(`Error: ${error.message}`, 'error');
    conversationText.innerHTML = `<div class="error">Error: ${error.message}</div>`;
  }
}

async function startRecording() {
    if (isRecording) {
        console.warn("Already recording.");
        return;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert("Your browser does not support audio recording.");
        return;
    }
    
    audioChunks = [];

    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });

        mediaRecorder.ondataavailable = e => {
            if (e.data.size > 0) audioChunks.push(e.data);
        };

        mediaRecorder.onstop = async () => {
            isRecording = false;
            const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
            stream.getTracks().forEach(track => track.stop());
            
            if (audioBlob.size > 0) {
                await getAIResponse(audioBlob);
            } else {
                showStatus('No audio was recorded. Please try again.', 'error');
                startBtn.disabled = false;
                stopBtn.disabled = true;
            }
        };

        mediaRecorder.start();
        isRecording = true;
        startBtn.disabled = true;
        stopBtn.disabled = false;
        showStatus('🎤 Recording... Speak now!', 'info');
        
    } catch (err) {
        console.error("Microphone error:", err);
        alert("Microphone access denied or failed. Please check your browser permissions.");
        startBtn.disabled = false;
        stopBtn.disabled = true;
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
        startBtn.disabled = false;
        stopBtn.disabled = true;
        showStatus('🛑 Recording stopped. Processing...', 'info');
    }
}

// --- EVENT LISTENERS ---

startBtn.addEventListener("click", startRecording);
stopBtn.addEventListener("click", stopRecording);

// This is the key change for a conversational feel.
// When the AI's audio finishes, automatically start recording the user's reply.
responseAudioPlayer.addEventListener('ended', () => {
  console.log("AI response finished. Starting next recording automatically.");
  // A brief, natural pause before starting to record again.
  setTimeout(() => {
    if (!startBtn.disabled) {
      startRecording();
    }
  }, 500);
});


// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
  initializeSession();
  resetConversationUI();
  // Hide the now-unused direct TTS elements to simplify the UI
  const ttsInputSection = document.getElementById('text')?.parentElement;
  if(ttsInputSection) ttsInputSection.style.display = 'none';
  const hrSeparator = document.querySelector('hr');
  if(hrSeparator) hrSeparator.style.display = 'none';
});
