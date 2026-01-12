from app.agents.categorizer import CategorizerAgent
from app.agents.summarizer import SummarizerAgent
from app.agents.transcriber import TranscriberAgent
import os
import shutil

# Instantiate Agents (Lazy loading better? Flask pattern usually creates instances)
# BaseAgent uses get_settings() which is cached, so instantiation is cheap.
categorizer = CategorizerAgent()
summarizer = SummarizerAgent()
# Transcriber models are heavy. Maybe lazy load.
transcriber = None

def get_transcriber():
    global transcriber
    if transcriber is None:
        transcriber = TranscriberAgent()
    return transcriber

class AIService:
    def categorize(self, content):
        return categorizer.categorize(content)

    def summarize(self, notes_list):
        if not notes_list:
            return "No active notes to summarize."
        
        notes_text = "\n".join([f"- [{row['category']}] {row['content']} (by {row['author']})" for row in notes_list])
        return summarizer.summarize(notes_text)

    def transcribe(self, file_storage):
        # Handle file upload logic here or in route?
        # Service should assume file path usually.
        # But Flask FileStorage needs saving.
        # Let's keep file saving in the Service or Route.
        # Logic in api/main.py: save temp, transcribe, delete.
        
        temp_filename = f"temp_{file_storage.filename}"
        file_storage.save(temp_filename)
        
        try:
            agent = get_transcriber()
            text = agent.transcribe(temp_filename)
            return text
        finally:
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
