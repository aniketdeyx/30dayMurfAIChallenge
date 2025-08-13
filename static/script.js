// 🤖 AI Voice Agent - Revamped Frontend Logic

// --- DOM ELEMENT REFERENCES ---
const recordButton = document.getElementById("record-button");
const responseAudioPlayer = document.getElementById("response-audio");
const statusMessage = document.getElementById("status-message");
const conversationView = document.getElementById("conversation-view");

// --- STATE VARIABLES ---
let mediaRecorder;
let audioChunks = [];
let sessionId = null;
let appState = "idle"; // idle | recording | processing

// --- HELPER FUNCTIONS ---

/**
 * Updates the UI and button state based on the application's current state.
 * @param {'idle' | 'recording' | 'processing'} newState The new state of the app.
 */
function setAppState(newState) {
  appState = newState;
  recordButton.className = `record-button ${newState}`;
  
  switch (newState) {
    case "idle":
      statusMessage.textContent = "Click the mic to speak";
      recordButton.disabled = false;
      break;
    case "recording":
      statusMessage.textContent = "Recording... Click to stop";
      recordButton.disabled = false;
      break;
    case "processing":
      statusMessage.textContent = "Thinking...";
      recordButton.disabled = true;
      break;
  }
}

/**
 * Appends a message to the conversation view.
 * @param {'user' | 'ai'} sender The sender of the message.
 * @param {string} text The message text.
 */
function addMessageToView(sender, text) {
  // Remove the initial starter message if it exists
  const starter = conversationView.querySelector('.conversation-starter');
  if (starter) starter.remove();

  const messageElement = document.createElement('div');
  messageElement.classList.add('chat-message', `${sender}-message`);
  
  const label = sender === 'user' ? 'You' : 'AI';
  
  messageElement.innerHTML = `
    <div class="label">${label}</div>
    <p>${text}</p>
  `;
  
  conversationView.appendChild(messageElement);
  // Scroll to the bottom to see the new message
  conversationView.scrollTop = conversationView.scrollHeight;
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
  }
  
  sessionId = currentSessionId;
  console.log(`Session ID: ${sessionId}`);
}

// --- CORE MEDIA LOGIC ---

async function startRecording() {
  if (appState !== "idle") return;

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioChunks = [];
    mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });

    mediaRecorder.ondataavailable = e => {
      if (e.data.size > 0) audioChunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
      const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
      stream.getTracks().forEach(track => track.stop());
      if (audioBlob.size > 0) {
        sendAudioToServer(audioBlob);
      } else {
        setAppState("idle"); // Go back to idle if no audio was captured
      }
    };

    mediaRecorder.start();
    setAppState("recording");
  } catch (err) {
    console.error("Microphone error:", err);
    alert("Microphone access denied. Please check your browser permissions.");
    setAppState("idle");
  }
}

function stopRecording() {
  if (appState === "recording" && mediaRecorder) {
    mediaRecorder.stop();
    setAppState("processing");
  }
}

// --- SERVER COMMUNICATION ---

async function sendAudioToServer(audioBlob) {
  setAppState("processing");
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
      addMessageToView('user', result.transcription);
      addMessageToView('ai', result.llm_response);
      
      responseAudioPlayer.src = result.audioFile;
      await responseAudioPlayer.play();
    } else {
      throw new Error('Invalid response from AI service.');
    }
  } catch (error) {
    console.error("Server error:", error);
    addMessageToView('ai', `Sorry, an error occurred: ${error.message}`);
    setAppState("idle");
  }
}


// --- EVENT LISTENERS ---

recordButton.addEventListener("click", () => {
  if (appState === "idle") {
    startRecording();
  } else if (appState === "recording") {
    stopRecording();
  }
});

responseAudioPlayer.addEventListener('ended', () => {
  console.log("AI response finished.");
  setAppState("idle");
  // Optional: automatically start recording again for a faster back-and-forth
  // setTimeout(startRecording, 500);
});


// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
  initializeSession();
  setAppState("idle");
});
