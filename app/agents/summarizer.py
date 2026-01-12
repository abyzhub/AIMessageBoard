from .base import BaseAgent
import textwrap

class SummarizerAgent(BaseAgent):
    def summarize(self, notes_text):
        prompt = textwrap.dedent(f"""
        Summarize the following family notes into a warm, organized Daily Briefing.
        Use Markdown formatting.
        
        Structure the response as follows:
        ### 📅 Today's Highlights
        (Mention clearly defined events or important general notes)
        
        ### 🛒 Shopping List
        (Bullet points of items needed, including who requested it, e.g. "- Milk (requested by Mom)")
        
        ### 🎗️ Reminders
        (Any to-dos or reminders, including who requested it)
        
        Notes:
        {notes_text}
        
        If a section has no items, omit it. Keep the tone cozy and helpful.
        """)
        return self.query(prompt)
