import os
from functools import lru_cache
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    def __init__(self):
        self.ai_provider = os.environ.get("AI_PROVIDER", "ollama").lower()
        self.openai_api_key = os.environ.get("OPENAI_API_KEY", "")
        self.ollama_url = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
        self.ollama_model = os.environ.get("OLLAMA_MODEL", "llama3:8b")
        self.openai_model = os.environ.get("OPENAI_MODEL", "gpt-3.5-turbo")

@lru_cache()
def get_settings():
    return Settings()
