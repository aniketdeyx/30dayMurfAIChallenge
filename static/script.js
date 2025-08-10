// 🤖 AI Voice Conversation - Voice-to-Voice AI powered by Gemini, AssemblyAI, and Murf.ai

// --- DOM ELEMENT REFERENCES ---
const ttsBtn = document.getElementById("tts-submit");
const textInput = document.getElementById("text");
const ttsAudio = document.getElementById("tts-audio");

const startBtn = document.getElementById("start-recording");
const stopBtn = document.getElementById("stop-recording");
const echoAudio = document.getElementById("echo-audio");
const uploadStatus = document.getElementById("upload-status");

const transcriptionContainer = document.getElementById("transcription-container");
const transcriptionText = document.getElementById("transcription-text");
const transcriptionDetails = document.getElementById("transcription-details");

// --- STATE VARIABLES ---
let mediaRecorder;
let audioChunks = [];

// --- HELPER FUNCTIONS ---
function showStatus(message, type = 'info') {
  // Clear any existing timeout
  if (window.statusTimeout) {
    clearTimeout(window.statusTimeout);
  }
  
  uploadStatus.textContent = message;
  // Simple class assignment for status styling
  uploadStatus.className = `status-message ${type}`;
  
  // Message disappears after 5 seconds
  window.statusTimeout = setTimeout(() => {
    uploadStatus.textContent = '';
    uploadStatus.className = 'status-message';
  }, 5000);
}

function resetTranscriptionUI() {
    transcriptionText.textContent = 'Click "Start Recording" and ask the AI anything...';
    transcriptionDetails.innerHTML = '';
}

// --- CORE LOGIC ---

/**
 * NEW: Voice-to-Voice AI Conversation
 * Sends recorded audio to the LLM endpoint for transcription, AI processing, and voice response.
 * @param {Blob} audioBlob The recorded audio blob.
 */
async function getAIResponse(audioBlob) {
  showStatus('🤖 Processing your voice with AI...', 'info');
  transcriptionText.textContent = 'Transcribing and thinking...';
  transcriptionDetails.innerHTML = '';
  echoAudio.style.display = 'none'; // Hide audio player initially

  const formData = new FormData();
  formData.append('audio_file', audioBlob, 'recording.webm');

  try {
    const response = await fetch('/llm/query', {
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
      
      // Display the conversation
      transcriptionText.innerHTML = `
        <div style="margin-bottom: 10px;">
          <strong>You said:</strong> "${result.transcription}"
        </div>
        <div>
          <strong>AI responds:</strong> "${result.llm_response}"
        </div>
      `;
      
      // Show conversation details
      transcriptionDetails.innerHTML = `
        <div style="color: #666; font-size: 0.9em; margin-top: 10px;">
          🎤 Transcribed → 🤖 AI Processed → 🔊 Voice Generated
        </div>
      `;
      
      // Play the AI voice response
      echoAudio.src = result.audioFile;
      echoAudio.style.display = 'block';
      await echoAudio.play();
      
    } else {
      throw new Error('Invalid response from AI service.');
    }

  } catch (error) {
    let errorMessage = 'Unknown error occurred';
    
    if (error.message) {
      errorMessage = error.message;
    } else if (typeof error === 'string') {
      errorMessage = error;
    } else if (error.toString) {
      errorMessage = error.toString();
    }
    
    showStatus(`Error: ${errorMessage}`, 'error');
    transcriptionText.textContent = `❌ Error: ${errorMessage}`;
  }
}

/**
 * LEGACY: Sends recorded audio to the backend to be echoed back in a Murf voice.
 * @param {Blob} audioBlob The recorded audio blob.
 */
async function getEcho(audioBlob) {
  showStatus('🤖 Preparing your echo...', 'info');
  transcriptionText.textContent = 'Sending your voice to the server...';
  transcriptionDetails.innerHTML = '';
  echoAudio.style.display = 'none'; // Hide audio player initially

  const formData = new FormData();
  formData.append('audio_file', audioBlob, 'recording.webm');

  try {
    const response = await fetch('/tts/echo', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || `Server error: ${response.status}`);
    }

    const result = await response.json();

    if (result.audioUrl) {
      showStatus('🔊 Here is your echo!', 'success');
      transcriptionText.textContent = "Echo received! Playing now...";
      echoAudio.src = result.audioUrl;
      echoAudio.style.display = 'block'; // Show the audio player
      await echoAudio.play();
    } else {
      throw new Error('Audio URL not found in the server response.');
    }

  } catch (error) {
    showStatus(`Error: ${error.message}`, 'error');
    transcriptionText.textContent = `❌ Error: ${error.message}`;
  }
}


// --- EVENT LISTENERS ---

// Text-to-Speech section
ttsBtn.addEventListener("click", async () => {
  const inputValue = textInput.value.trim();
  if (!inputValue) {
    alert("Please enter some text!");
    return;
  }

  ttsBtn.disabled = true;
  ttsBtn.textContent = "Generating...";
  ttsAudio.style.display = 'none';

  try {
    const response = await fetch("/generate-audio/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: inputValue })
    });

    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

    const data = await response.json();
    if (data.audioFile) {
      ttsAudio.src = data.audioFile;
      ttsAudio.style.display = 'block';
      await ttsAudio.play();
    }
  } catch (error) {
    console.error("TTS error:", error);
    alert("Failed to generate audio.");
  } finally {
    ttsBtn.disabled = false;
    ttsBtn.textContent = "Submit";
  }
});

// Recording section
startBtn.addEventListener("click", async () => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    alert("Your browser does not support audio recording.");
    return;
  }
  
  audioChunks = [];
  resetTranscriptionUI();

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);

    mediaRecorder.ondataavailable = e => {
      audioChunks.push(e.data);
    };

    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
      
      // Stop all tracks on the stream to turn off the mic light
      stream.getTracks().forEach(track => track.stop());
      
      if (audioBlob.size > 0) {
        // Call the new AI conversation function
        await getAIResponse(audioBlob);
      } else {
        showStatus('No audio recorded.', 'error');
      }
    };

    mediaRecorder.start();
    startBtn.disabled = true;
    stopBtn.disabled = false;
    showStatus('🎤 Recording... Speak now!', 'info');
    
  } catch (err) {
    console.error("Microphone error:", err);
    alert("Microphone access denied or failed. Please check your browser permissions.");
    startBtn.disabled = false;
    stopBtn.disabled = true;
  }
});

stopBtn.addEventListener("click", () => {
  if (mediaRecorder && mediaRecorder.state !== "inactive") {
    mediaRecorder.stop();
    startBtn.disabled = false;
    stopBtn.disabled = true;
    showStatus('🛑 Recording stopped. Processing...', 'info');
  }
});

// Initialize UI on page load
document.addEventListener('DOMContentLoaded', resetTranscriptionUI);
