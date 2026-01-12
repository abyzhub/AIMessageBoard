from api.config import get_settings
settings = get_settings()
import os

if settings.ai_provider == "openai":
    from openai import OpenAI
    client = OpenAI(api_key=settings.openai_api_key)
else:
    from faster_whisper import WhisperModel

# Use a small model for speed. 'tiny' or 'base' are good for Pi. 
MODEL_SIZE = "tiny" 

class TranscriberAgent:
    def __init__(self):
        self.provider = settings.ai_provider
        self.model = None
        
        if self.provider != "openai":
            print(f"Loading Local Whisper model: {MODEL_SIZE}...")
            self.model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
            print("Local Whisper model loaded.")

    def transcribe(self, audio_file_path):
        try:
            if self.provider == "openai":
                with open(audio_file_path, "rb") as audio_file:
                    transcription = client.audio.transcriptions.create(
                        model="whisper-1", 
                        file=audio_file
                    )
                return transcription.text.strip()
            else:
                # Local Fallback
                segments, info = self.model.transcribe(audio_file_path, beam_size=5)
                text = " ".join([segment.text for segment in segments])
                return text.strip()
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
