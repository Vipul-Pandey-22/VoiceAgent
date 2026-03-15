import asyncio
from audio_handler import AudioHandler
from stt_handler import STTHandler
from llm_handler import LLMHandler
from tts_handler import TTSHandler

async def main():
    print("--- Dubai Real Estate Voice Assistant ---")
    print("Initializing components...")
    
    try:
        audio = AudioHandler()
        stt = STTHandler()
        llm = LLMHandler()
        tts = TTSHandler()
    except Exception as e:
        print(f"Initialization Error: {e}")
        return

    print("System Ready!")
    print("Controls: Press Enter to start recording (5 seconds), or 'q' then Enter to quit.")

    while True:
        # We use a wrapper or threading to not block the loop for input, but for CLI simpler is:
        user_input = await asyncio.to_thread(input, "\n[Press Enter to Speak, 'q' to quit]: ")
        user_input = user_input.strip().lower()
        
        if user_input == 'q':
            print("Goodbye!")
            break
        
        # 1. Record
        audio_file = audio.record_audio(duration=5)
        
        # 2. Transcribe
        print("Transcribing...")
        text = await stt.transcribe(audio_file)
        print(f"You said: {text}")
        
        if text.startswith("Error"):
            print(text)
            continue
            
        # 3. LLM Processing
        print("Assistant: ", end="", flush=True)
        response_text = ""
        async for chunk in llm.stream_response(text):
            print(chunk, end="", flush=True)
            response_text += chunk
        print()
        
        # 4. Speak
        print("Speaking...")
        tts.speak(response_text)

if __name__ == "__main__":
    asyncio.run(main())
