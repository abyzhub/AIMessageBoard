from app.models.database import get_db
import datetime

class NoteService:
    def get_active_notes(self):
        db = get_db()
        notes = []
        for row in db["notes"].rows:
            # Filter out archived/done
            if not row.get("is_archived") and not row.get("is_done"):
                notes.append(row)
        # Sort desc
        notes.sort(key=lambda x: x["id"], reverse=True)
        return notes

    def get_archived_notes(self):
        db = get_db()
        notes = []
        for row in db["notes"].rows:
            if row.get("is_archived") or row.get("is_done"):
                notes.append(row)
        notes.sort(key=lambda x: x["id"], reverse=True)
        return notes

    def create_note(self, content, author="Guest", category="General", is_reminder=0):
        db = get_db()
        created_at = datetime.datetime.now().isoformat()
        return db["notes"].insert({
            "content": content,
            "author": author,
            "category": category,
            "created_at": created_at,
            "is_reminder": 1 if is_reminder else 0,
            "reminder_datetime": None,
            "is_archived": 0,
            "is_done": 0
        }).last_rowid

    def delete_note(self, note_id):
        db = get_db()
        db["notes"].delete(note_id)

    def update_note(self, note_id, updates):
        # updates is a dict
        db = get_db()
        # Convert bools to ints if necessary, though sqlite-utils handles some. 
        # Safest to force ints for 0/1 columns if schema defined as int.
        data = {}
        if "is_archived" in updates:
            data["is_archived"] = 1 if updates["is_archived"] else 0
        if "is_done" in updates:
            data["is_done"] = 1 if updates["is_done"] else 0
        
        if data:
            db["notes"].update(note_id, data)

    def bulk_mark_done(self, note_ids):
        if not note_ids:
            return
        db = get_db()
        # Iterate and update. sqlite-utils doesn't have a clean "update where in list" 
        # without raw SQL or looping. Looping is fine for small scale.
        for nid in note_ids:
            db["notes"].update(nid, {"is_done": 1, "is_archived": 1})

    def get_notes_for_summary(self):
        # reuse get_active_notes? logic in api/main.py was same.
        return self.get_active_notes()
