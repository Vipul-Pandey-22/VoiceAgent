import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import os
import tempfile

class AudioHandler:
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.temp_dir = tempfile.gettempdir()

    def record_audio(self, duration=5):
        """Records audio for a fixed duration."""
        print(f"Recording for {duration} seconds...")
        recording = sd.rec(int(duration * self.sample_rate), samplerate=self.sample_rate, channels=1, dtype='int16')
        sd.wait()  # Wait until recording is finished
        
        temp_filename = os.path.join(self.temp_dir, "input_audio.wav")
        wav.write(temp_filename, self.sample_rate, recording)
        print(f"Recording saved to {temp_filename}")
        return temp_filename

    def record_until_silence(self, threshold=0.01, silence_duration=2):
        """Placeholder for a more advanced VAD (Voice Activity Detection) recorder."""
        # For simplicity in this version, we'll use fixed duration or simple keypress-based recording in main.
        pass

if __name__ == "__main__":
    handler = AudioHandler()
    handler.record_audio(3)
