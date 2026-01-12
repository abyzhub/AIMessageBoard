import sqlite3
from flask import g
from sqlite_utils import Database

DATABASE = "notes.db"

def get_db():
    if 'db' not in g:
        g.db = Database(sqlite3.connect(DATABASE))
        # Ensure schema exists using g.db
        if "notes" not in g.db.table_names():
             g.db["notes"].create({
                "id": int,
                "content": str,
                "author": str,
                "category": str,
                "created_at": str,
                "is_reminder": int,
                "reminder_datetime": str,
                "is_archived": int,
                "is_done": int
            }, pk="id")
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    # sqlite_utils specific close usage if needed, or just let connection close?
    # sqlite-utils wraps a connection. Usually we close the connection.
    # But sqlite_utils.Database doesn't have close() directly? It uses .conn.close()
    if db is not None:
        db.conn.close()

def init_app(app):
    app.teardown_appcontext(close_db)
