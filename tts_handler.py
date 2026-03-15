import asyncio
import edge_tts
import pygame
import os
import tempfile
import time

class TTSHandler:
    def __init__(self, voice="en-US-GuyNeural"):
        self.voice = voice
        self.temp_dir = tempfile.gettempdir()
        self.audio_available = False
        try:
            pygame.mixer.init()
            self.audio_available = True
        except Exception as e:
            # Headless environment (like Docker)
            print(f"Audio hardware not found, local playback disabled: {e}")

    async def _generate_speech_file(self, text, output_path):
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)

    async def generate_audio_file_async(self, text, output_path=None):
        """Asynchronously generates a speech file and returns the path."""
        if not text:
            return None
        
        if output_path is None:
            output_path = os.path.join(self.temp_dir, f"speech_{int(time.time())}.mp3")
        
        await self._generate_speech_file(text, output_path)
        return output_path

    def speak(self, text):
        """Synchronous version for CLI. Uses a new event loop only if one isn't running."""
        if not text:
            return
            
        output_path = os.path.join(self.temp_dir, f"speech_{int(time.time())}.mp3")
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # This should not happen in CLI main, but for safety:
                print("Warning: Event loop already running. Use generate_audio_file_async instead.")
                return
            loop.run_until_complete(self._generate_speech_file(text, output_path))
        except RuntimeError:
            asyncio.run(self._generate_speech_file(text, output_path))

        if not self.audio_available:
            print(f"Speech generated at {output_path} (Local playback skipped)")
            return

        try:
            pygame.mixer.music.load(output_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        except Exception as e:
            print(f"Error playing audio: {e}")
        finally:
             if self.audio_available:
                try:
                    pygame.mixer.music.unload()
                except:
                    pass

if __name__ == "__main__":
    handler = TTSHandler()
    handler.speak("Testing complete async refactor.")
