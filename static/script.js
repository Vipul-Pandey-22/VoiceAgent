let mediaRecorder;
let audioChunks = [];
let audioContext;
let analyser;
let micStream;
let isRecording = false;
let isProcessing = false;
let agentIsSpeaking = false;
let silenceStart = 0;
let vadEnabled = false;

const SILENCE_THRESHOLD = 0.015;
const SILENCE_DURATION = 1500; 

const recordBtn = document.getElementById('record-btn');
const vadToggle = document.getElementById('vad-toggle');
const statusText = document.getElementById('status-text');
const visualizer = document.querySelector('.circle');
const chatDisplay = document.getElementById('chat-display');

// Volume bar for visual feedback
let volumeBar = document.getElementById('volume-bar');
if (!volumeBar) {
    const container = document.querySelector('.vad-toggle-container');
    volumeBar = document.createElement('div');
    volumeBar.id = 'volume-bar';
    container.parentNode.insertBefore(volumeBar, container.nextSibling);
}

vadToggle.addEventListener('change', async (e) => {
    vadEnabled = e.target.checked;
    if (vadEnabled) {
        statusText.innerText = 'Initializing Mic...';
        await initMic();
        statusText.innerText = 'Hands-free active';
    } else {
        statusText.innerText = 'Ready';
        if (volumeBar) volumeBar.style.width = '0%';
    }
});

recordBtn.addEventListener('click', async () => {
    if (audioContext && audioContext.state === 'suspended') {
        await audioContext.resume();
    }
    
    if (!isRecording) {
        startRecording();
    } else {
        stopRecording();
    }
});

async function initMic() {
    try {
        if (!micStream) {
            micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
        }
        
        if (!audioContext) {
            audioContext = new (window.AudioContext || window.webkitAudioContext)();
            const source = audioContext.createMediaStreamSource(micStream);
            analyser = audioContext.createAnalyser();
            analyser.fftSize = 256;
            source.connect(analyser);
        }
        
        if (audioContext.state === 'suspended') {
            await audioContext.resume();
        }
        
        requestAnimationFrame(processAudio);
    } catch (err) {
        console.error('Mic init error:', err);
        statusText.innerText = 'Mic access denied';
    }
}

function processAudio() {
    if (!vadEnabled || agentIsSpeaking || isProcessing) {
        if (volumeBar) volumeBar.style.width = '0%';
        requestAnimationFrame(processAudio);
        return;
    }

    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Float32Array(bufferLength);
    analyser.getFloatTimeDomainData(dataArray);

    let sum = 0;
    for (let i = 0; i < bufferLength; i++) {
        sum += dataArray[i] * dataArray[i];
    }
    const rms = Math.sqrt(sum / bufferLength);

    if (volumeBar) {
        const vol = Math.min(100, rms * 500);
        volumeBar.style.width = `${vol}%`;
    }

    if (rms > SILENCE_THRESHOLD) {
        if (!isRecording) {
            startRecording();
        }
        silenceStart = 0;
    } else if (isRecording) {
        if (silenceStart === 0) silenceStart = Date.now();
        if (Date.now() - silenceStart > SILENCE_DURATION) {
            stopRecording();
            silenceStart = 0;
        }
    }

    requestAnimationFrame(processAudio);
}

async function startRecording() {
    if (isRecording) return;
    try {
        if (!micStream) {
            micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
        }
        
        mediaRecorder = new MediaRecorder(micStream);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => audioChunks.push(event.data);
        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
            sendAudioToBackend(audioBlob);
        };

        mediaRecorder.start();
        isRecording = true;
        updateUI(true);
    } catch (err) {
        console.error('Start record error:', err);
    }
}

function stopRecording() {
    if (!isRecording) return;
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
    }
    isRecording = false;
    updateUI(false);
}

function updateUI(recording) {
    if (recording) {
        recordBtn.innerText = 'Listening...';
        recordBtn.classList.add('recording');
        visualizer.classList.add('recording');
        statusText.innerText = 'I am listening...';
    } else {
        recordBtn.innerText = 'Start Talking';
        recordBtn.classList.remove('recording');
        visualizer.classList.remove('recording');
        statusText.innerText = 'Processing...';
    }
}

async function sendAudioToBackend(blob) {
    if (blob.size < 500) {
        statusText.innerText = vadEnabled ? 'Ready (Listening)' : 'Ready';
        return;
    }

    isProcessing = true; // Lock the system
    const formData = new FormData();
    formData.append('file', blob, 'recording.webm');

    try {
        const response = await fetch('/voice-to-voice', {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            addMessage(data.user_text, 'user');
            addMessage(data.ai_text, 'ai', data.audio_url);
            playResponse(data.audio_url);
        } else {
            const errData = await response.json();
            statusText.innerText = 'Error: ' + (errData.detail || 'Server error');
            isProcessing = false; // Unlock on error
        }
    } catch (err) {
        console.error('Network Error:', err);
        statusText.innerText = 'Network error';
        isProcessing = false; // Unlock on network error
    } finally {
        // We only unlock here if the agent hasn't started speaking yet
        // If the agent started speaking, playResponse will handle the final unlock
        if (!agentIsSpeaking) {
            isProcessing = false;
            statusText.innerText = vadEnabled ? 'Ready (Listening)' : 'Ready';
        }
    }
}

function addMessage(text, role, audioUrl = null) {
    const bubble = document.createElement('div');
    bubble.classList.add('bubble', role);
    bubble.innerText = text;
    
    if (role === 'ai' && audioUrl) {
        const playIcon = document.createElement('span');
        playIcon.innerHTML = ' 🔊';
        playIcon.style.cursor = 'pointer';
        playIcon.title = 'Play again';
        playIcon.onclick = () => playResponse(audioUrl);
        bubble.appendChild(playIcon);
    }

    chatDisplay.appendChild(bubble);
    chatDisplay.scrollTop = chatDisplay.scrollHeight;
    return bubble;
}

async function playResponse(url) {
    const audio = new Audio(url);
    agentIsSpeaking = true;
    statusText.innerText = 'Speaking...';
    
    try {
        await audio.play();
    } catch (err) {
        console.error("Playback blocked", err);
        statusText.innerText = 'Click speaker to play';
        agentIsSpeaking = false;
        return;
    }

    audio.onended = () => {
        agentIsSpeaking = false;
        isProcessing = false; // System is now fully free
        statusText.innerText = vadEnabled ? 'Ready (Listening)' : 'Ready';
    };
}
