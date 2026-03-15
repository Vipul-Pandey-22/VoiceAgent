import os
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

class STTHandler:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        self.client = AsyncGroq(api_key=self.api_key)

    async def transcribe(self, audio_file_path):
        """Transcribes audio file using Groq Whisper API."""
        if not os.path.exists(audio_file_path):
            return "Error: Audio file not found."

        try:
            with open(audio_file_path, "rb") as file:
                transcription = await self.client.audio.transcriptions.create(
                    file=(audio_file_path, file.read()),
                    model="whisper-large-v3",
                    response_format="text",
                )
            return transcription
        except Exception as e:
            return f"Error during transcription: {str(e)}"

if __name__ == "__main__":
    # Test with a dummy file if needed
    pass
