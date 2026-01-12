import subprocess
import shlex
import re

class AppleRemindersService:
    def __init__(self):
        self.mapping = {
            "Shopping": "Family Shopping",
            "Reminder": "Family Reminders"
        }

    def _reminder_exists(self, title, list_name):
        # Check if reminder already exists to avoid duplicates
        safe_title = title.replace('"', '\\"')
        script = f'''
        tell application "Reminders"
            if (exists list "{list_name}") then
                set myList to list "{list_name}"
                return (exists (reminders of myList whose name is "{safe_title}"))
            else
                return false
            end if
        end tell
        '''
        try:
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            return "true" in result.stdout.strip()
        except:
            return False

    def add_to_reminders(self, title, category, note_body=""):
        target_list = self.mapping.get(category)
        if not target_list:
            return  

        # Check existence first
        if self._reminder_exists(title, target_list):
            print(f"Skipping '{title}' - already in '{target_list}'")
            return

        safe_title = title.replace('"', '\\"')
        safe_body = note_body.replace('"', '\\"') if note_body else ""
        
        script = f'''
        tell application "Reminders"
            if not (exists list "{target_list}") then
                make new list with properties {{name:"{target_list}"}}
            end if
            set myList to list "{target_list}"
            make new reminder at end of myList with properties {{name:"{safe_title}", body:"{safe_body}"}}
        end tell
        '''

        try:
            subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            print(f"Synced '{title}' to Reminders list '{target_list}'.")
        except Exception as e:
            print(f"Exception syncing to Reminders: {e}")

    def parse_summary_to_dict(self, summary_text):
        """
        Parses Markdown summary into a dictionary.
        Returns: {'Shopping': ['Item 1'], 'Reminder': ['Item 2']}
        """
        data = {"Shopping": [], "Reminder": []}
        lines = summary_text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if "Shopping List" in line and "###" in line:
                current_section = "Shopping"
                continue
            elif "Reminders" in line and "###" in line:
                current_section = "Reminder"
                continue
            elif line.startswith("###"):
                current_section = None
                continue
                
            if current_section and (line.startswith("- ") or line.startswith("* ")):
                item_text = line[2:].strip()
                # Remove any markdown bolding/formatting
                item_text = item_text.replace("**", "").replace("*", "")
                data[current_section].append(item_text)
        return data

    def parse_and_sync(self, summary_text):
        # Legacy/Server-side sync method
        if not self.is_mac:
            return
            
        data = self.parse_summary_to_dict(summary_text)
        for category, items in data.items():
            for item in items:
                self.add_to_reminders(item, category, "Synced from AI Summary")
