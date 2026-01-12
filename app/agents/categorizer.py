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
