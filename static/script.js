const ttsBtn = document.getElementById("tts-submit");
const textInput = document.getElementById("text");
const ttsAudio = document.getElementById("tts-audio");

const startBtn = document.getElementById("start-recording");
const stopBtn = document.getElementById("stop-recording");
const echoAudio = document.getElementById("echo-audio");
const uploadStatus = document.getElementById("upload-status");

let mediaRecorder;
let audioChunks = [];

// Utility function to show status messages
function showStatus(message, type = 'info', duration = 5000) {
  uploadStatus.textContent = message;
  uploadStatus.className = `status-message ${type} show`;
  
  if (duration > 0) {
    setTimeout(() => {
      uploadStatus.className = 'status-message';
    }, duration);
  }
}

// Function to upload audio file to server
async function uploadAudioFile(audioBlob) {
  try {
    showStatus('Uploading audio file...', 'uploading', 0);
    
    const formData = new FormData();
    formData.append('audio_file', audioBlob, 'recording.webm');
    
    const response = await fetch('http://127.0.0.1:8000/upload-audio/', {
      method: 'POST',
      body: formData
    });
    
    if (!response.ok) {
      throw new Error(`Upload failed: ${response.status}`);
    }
    
    const result = await response.json();
    
    if (result.success) {
      const fileInfo = `
        <div class="file-info">
          📁 ${result.filename}<br>
          📊 Size: ${result.size_mb} MB<br>
          🔧 Type: ${result.content_type}
        </div>
      `;
      uploadStatus.innerHTML = `✅ Upload successful!${fileInfo}`;
      uploadStatus.className = 'status-message success show';
    } else {
      throw new Error('Upload response indicates failure');
    }
    
  } catch (error) {
    console.error('Upload error:', error);
    showStatus(`❌ Upload failed: ${error.message}`, 'error');
  }
}

// --- TTS Section ---
ttsBtn.addEventListener("click", async () => {
  const inputValue = textInput.value.trim();
  if (!inputValue) {
    alert("Please enter some text!");
    return;
  }

  ttsBtn.disabled = true;
  ttsBtn.textContent = "Generating...";

  try {
    const response = await fetch("http://127.0.0.1:8000/generate-audio/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: inputValue })
    });

    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

    const data = await response.json();
    if (data.audioFile) {
      ttsAudio.src = data.audioFile;
      ttsAudio.style.display = "block";
      await ttsAudio.play().catch(() => {});
    }
  } catch (error) {
    console.error("Error generating audio:", error);
    alert("Failed to generate audio.");
  } finally {
    ttsBtn.disabled = false;
    ttsBtn.textContent = "Submit";
  }
});

// --- Echo Bot Section ---
startBtn.addEventListener("click", async () => {
  audioChunks = [];

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);

    mediaRecorder.ondataavailable = e => audioChunks.push(e.data);

    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
      const audioUrl = URL.createObjectURL(audioBlob);
      echoAudio.src = audioUrl;
      echoAudio.style.display = "block";
      echoAudio.play().catch(err => console.log("Playback failed:", err));
      
      // Upload the audio file to the server
      await uploadAudioFile(audioBlob);
    };

    mediaRecorder.start();
    startBtn.disabled = true;
    stopBtn.disabled = false;
    showStatus('🎤 Recording in progress...', 'info', 0);
  } catch (err) {
    alert("Microphone access denied or failed.");
    console.error("Microphone error:", err);
  }
});

stopBtn.addEventListener("click", () => {
  if (mediaRecorder && mediaRecorder.state !== "inactive") {
    mediaRecorder.stop();
    startBtn.disabled = false;
    stopBtn.disabled = true;
    showStatus('🛑 Recording stopped. Processing...', 'info', 2000);
  }
});
