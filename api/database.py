from sqlite_utils import Database
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "notes.db")

def get_db():
    db = Database(DB_PATH)
    # Create notes table if not exists
    if "notes" not in db.table_names():
        db["notes"].create({
            "id": int,
            "content": str,
            "author": str,
            "category": str,
            "created_at": str,  # ISO format
            "is_reminder": int, # 0 or 1
            "reminder_datetime": str, # Optional ISO format
            "is_archived": int, # 0 or 1
            "is_done": int      # 0 or 1
        }, pk="id")
    return db
