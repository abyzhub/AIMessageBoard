import requests
from openai import OpenAI
from app.config import get_settings

class BaseAgent:
    def __init__(self):
        self.settings = get_settings()
        self.provider = self.settings.ai_provider
        
        if self.provider == "openai":
            if not self.settings.openai_api_key:
                print("WARNING: OpenAI provider selected but OPENAI_API_KEY is missing.")
            self.client = OpenAI(api_key=self.settings.openai_api_key)
            self.model = self.settings.openai_model
        else:
            self.model = self.settings.ollama_model
            self.api_url = self.settings.ollama_url

    def query(self, prompt):
        if self.provider == "openai":
            return self._query_openai(prompt)
        else:
            return self._query_ollama(prompt)

    def _query_openai(self, prompt):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant for a family message board."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error querying OpenAI: {e}")
            return None

    def _query_ollama(self, prompt):
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            print(f"Error querying Ollama: {e}")
            return None
