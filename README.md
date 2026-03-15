# Akoni: Luxury Real Estate Voice AI Agent

Akoni is a high-performance, hands-free voice assistant designed specifically for the Dubai luxury real estate market. It combines cutting-edge AI for speech recognition, conversational logic, and natural speech synthesis into a premium web experience.

## ✨ Features

- **Hands-Free (VAD)**: Intelligent Voice Activity Detection automatically starts and stops recording when you speak.
- **Persistent Memory**: Saves and loads conversation history from `memory.json`, allowing the agent to remember context across server restarts.
- **Luxury Sales Persona**: Specialized system prompt optimized for Dubai real estate (ROI, Golden Visa, area insights).
- **Fast Execution**: Powered by Groq (Llama-3 & Whisper) for near-instant responses.
- **Premium UI**: Modern, glassmorphic design with real-time volume visualization.

## 🏗️ Architecture

The system follows a modular "Handler" architecture to ensure speed and maintainability:

1.  **Frontend (Vanilla JS)**:
    - Handles high-level VAD (Voice Activity Detection) using the Web Audio API.
    - Manages audio capture via `MediaRecorder`.
    - Displays a clean chat interface and handles manual audio playback fallbacks.

2.  **Backend (FastAPI)**:
    - Orchestrates the pipeline from audio upload to response delivery.
    - Serves static assets and temporary audio files.

3.  **Core Modules (Python)**:
    - `stt_handler.py`: Uses Groq Whisper API for lightning-fast transcription.
    - `llm_handler.py`: Manages the Llama-3 model, sales persona, and `memory.json` persistence.
    - `tts_handler.py`: Generates high-quality natural speech using `edge-tts`.
    - `audio_handler.py`: (Internal components for CLI-based interaction).

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI, Uvicorn.
- **AI APIs**: Groq (Whisper-large-v3, Llama-3.3-70b).
- **Speech**: Edge-TTS (Microsoft Neural Voices).
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (ES6+).
- **Environment**: `uv` for lightning-fast package management.

## 🚀 Setup & Installation

### 1. Prerequisites

- [Python 3.10+](https://www.python.org/downloads/)
- [uv](https://github.com/astral-sh/uv) (Recommended) or `pip`
- A [Groq API Key](https://console.groq.com/)

### 2. Configuration

Create a `.env` file in the `voice_assistant` directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Installation & Virtual Environment

You can set up the project using either **uv** (recommended for speed) or standard **pip**.

#### Option A: Using uv (Fastest)
```bash
# Sync dependencies automatically
uv sync
```

#### Option B: Using standard Pip & Venv
If you don't have `uv`, follow these standard Python steps:

1. **Create a virtual environment:**
   ```bash
   # Windows
   python -m venv .venv
   ```

2. **Activate the environment:**
   ```bash
   # Windows
   .venv\Scripts\activate
   
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### 4. Running the Application

Start the FastAPI server:

```bash
uv run python app.py
```

Then, open your browser and navigate to:
**[http://localhost:8090](http://localhost:8090)**

## 🐳 Docker Support

You can also run the voice agent using Docker:

### 1. Build the Image
```bash
docker build -t akoni-voice-agent .
```

### 2. Run the Container
```bash
docker run -p 8090:8090 --env-file .env akoni-voice-agent
```
_Note: Ensure your `.env` file contains your `GROQ_API_KEY`._

## 📂 Directory Structure

- `app.py`: Main backend entry point.
- `llm_handler.py`: AI logic and memory management.
- `stt_handler.py`: Speech-to-text integration.
- `tts_handler.py`: Text-to-speech engine.
- `static/`: Frontend assets (HTML, CSS, JS).
- `temp_audio/`: Storage for generated voice responses.
- `memory.json`: Persistent conversation history.

## 🎙️ Sample Results
If you want to listen to the AI's generated voice responses, you can find the `.mp3` files in the `temp_audio/` directory. Each file is named with a unique ID corresponding to a specific response from Akoni.

---

_Created by Vipul for Akoni Real Estate._

# For Better Readability Convert This .text File Into .md
