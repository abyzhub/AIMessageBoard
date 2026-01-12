from .base import BaseAgent
import textwrap

class CategorizerAgent(BaseAgent):
    def categorize(self, text):
        prompt = textwrap.dedent(f"""
        You are an assistant that categorizes family notes.
        Categories: Shopping, Event, Reminder, General.
        
        Note: "{text}"
        
        Reply ONLY with the category name.
        """)
        response = self.query(prompt)
        if response:
            # Simple cleaning
            for cat in ["Shopping", "Event", "Reminder", "General"]:
                if cat.lower() in response.lower():
                    return cat
        return "General"

class SummarizerAgent(BaseAgent):
    def summarize(self, notes_text):
        prompt = textwrap.dedent(f"""
        Summarize the following family notes into a warm, organized Daily Briefing.
        Use Markdown formatting.
        
        Structure the response as follows:
        ### 📅 Today's Highlights
        (Mention clearly defined events or important general notes)
        
        ### 🛒 Shopping List
        (Bullet points of items needed)
        
        ### 🎗️ Reminders
        (Any to-dos or reminders)
        
        Notes:
        {notes_text}
        
        If a section has no items, omit it. Keep the tone cozy and helpful.
        """)
        return self.query(prompt)

