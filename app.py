from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import os
import shutil
import uuid
import json
import logging
from stt_handler import STTHandler
from llm_handler import LLMHandler
from tts_handler import TTSHandler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Create necessary directories
os.makedirs("static", exist_ok=True)
os.makedirs("temp_audio", exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize handlers
stt = STTHandler()
llm = LLMHandler()
tts = TTSHandler()

@app.get("/", response_class=HTMLResponse)
async def get_ui():
    with open("static/index.html", "r") as f:
        return f.read()

@app.post("/voice-to-voice")
async def voice_to_voice(file: UploadFile = File(...)):
    # 1. Save uploaded audio blob
    temp_input_path = f"temp_audio/{uuid.uuid4()}.webm"
    try:
        with open(temp_input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"--- New Request: {os.path.basename(temp_input_path)} ---")
        
        # 2. Transcribe
        logger.info("Transcribing audio...")
        transcription = await stt.transcribe(temp_input_path)
        if transcription.startswith("Error"):
            logger.error(f"STT Error: {transcription}")
            raise HTTPException(status_code=500, detail=transcription)

        logger.info(f"User said: {transcription}")
        
        # 3. LLM Response (Full)
        logger.info("Getting LLM response...")
        ai_text = await llm.get_response(transcription)
        logger.info(f"AI Response complete: {ai_text[:50]}...")
        
        if not ai_text.strip():
            logger.warning("AI response was empty!")
            raise HTTPException(status_code=500, detail="AI generated an empty response")

        # 4. Generate Speech
        logger.info("Generating audio file...")
        output_filename = f"temp_audio/{uuid.uuid4()}.mp3"
        await tts.generate_audio_file_async(ai_text, output_filename)
        
        logger.info(f"Audio ready: {output_filename}")
        
        return {
            "user_text": transcription,
            "ai_text": ai_text,
            "audio_url": f"/audio/{os.path.basename(output_filename)}"
        }

    except Exception as e:
        logger.exception("Error in voice_to_voice")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_input_path):
            os.remove(temp_input_path)

@app.get("/audio/{filename}")
async def get_audio(filename: str):
    file_path = os.path.join("temp_audio", filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg")
    raise HTTPException(status_code=404, detail="Audio file not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8090)
