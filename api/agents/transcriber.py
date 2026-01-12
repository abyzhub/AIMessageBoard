import os
from faster_whisper import WhisperModel

# Use a small model for speed. 'tiny' or 'base' are good for Pi. 
# 'distil-medium.en' is also great if memory allows.
MODEL_SIZE = "tiny" 

class TranscriberAgent:
    def __init__(self):
        # Run on CPU for broad compatibility (Pi), or cuda if available on generic linux
        # For Mac (MPS), faster-whisper might default to CPU. 
        # 'auto' usually does the right thing.
        print(f"Loading Whisper model: {MODEL_SIZE}...")
        self.model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
        print("Whisper model loaded.")

    def transcribe(self, audio_file_path):
        try:
            segments, info = self.model.transcribe(audio_file_path, beam_size=5)
            text = " ".join([segment.text for segment in segments])
            return text.strip()
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
