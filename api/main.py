from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import datetime
from database import get_db

app = FastAPI(title="Family Message Board API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://192.168.86.249:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Note(BaseModel):
    content: str
    author: str = "Anonymous"
    category: str = "General"
    is_reminder: bool = False
    reminder_datetime: Optional[str] = None
    is_archived: bool = False
    is_done: bool = False

class NoteInDB(Note):
    id: int
    created_at: str

@app.get("/")
def read_root():
    return {"message": "Family Message Board API is running"}

@app.get("/notes", response_model=List[NoteInDB])
def get_notes():
    db = get_db()
    notes = []
    for row in db["notes"].rows:
        notes.append(NoteInDB(
            id=row["id"],
            content=row["content"],
            author=row["author"],
            category=row["category"],
            created_at=row["created_at"],
            is_reminder=bool(row["is_reminder"]),
            reminder_datetime=row["reminder_datetime"],
            is_archived=bool(row.get("is_archived", 0)),
            is_done=bool(row.get("is_done", 0))
        ))
    # Filter out archived notes
    notes = [n for n in notes if not n.is_archived]
    # Sort by ID desc (newest first)
    notes.sort(key=lambda x: x.id, reverse=True)
    return notes

@app.get("/notes/archive", response_model=List[NoteInDB])
def get_archived_notes():
    db = get_db()
    notes = []
    for row in db["notes"].rows:
        if row.get("is_archived") or row.get("is_done"):
            notes.append(NoteInDB(
                id=row["id"],
                content=row["content"],
                author=row["author"],
                category=row["category"],
                created_at=row["created_at"],
                is_reminder=bool(row["is_reminder"]),
                reminder_datetime=row["reminder_datetime"],
                is_archived=bool(row.get("is_archived", 0)),
                is_done=bool(row.get("is_done", 0))
            ))
    # Sort by ID desc (newest first)
    notes.sort(key=lambda x: x.id, reverse=True)
    return notes

@app.post("/notes", response_model=NoteInDB)
def create_note(note: Note):
    db = get_db()
    created_at = datetime.datetime.now().isoformat()
    # Basic logic, will enhance with Agents later
    pk = db["notes"].insert({
        "content": note.content,
        "author": note.author,
        "category": note.category,
        "created_at": created_at,
        "is_reminder": 1 if note.is_reminder else 0,
        "reminder_datetime": note.reminder_datetime,
        "is_archived": 1 if note.is_archived else 0,
        "is_done": 1 if note.is_done else 0
    }).last_rowid
    
    # Trigger async categorization (optional, or do synchronous for now to keep it simple)
    # For MVP, we might want the frontend to call /categorize first OR do it here.
    # Let's keep it simple: Frontend sends content, we verify category if not provided, 
    # but the User Story implies auto-categorization.
    # Let's NOT do it in create_note to avoid latency. Frontend can "suggest" or backend background task.
    # Current requirement: "POST /categorize".
    
    return NoteInDB(
        id=pk,
        created_at=created_at,
        **note.model_dump()
    )

# Agent Instantiation
from agents.impl import CategorizerAgent, SummarizerAgent
categorizer = CategorizerAgent()
summarizer = SummarizerAgent()

class CategorizeRequest(BaseModel):
    content: str

@app.post("/categorize")
def categorize_note(req: CategorizeRequest):
    category = categorizer.categorize(req.content)
    return {"category": category}

@app.post("/summarize/day")
def summarize_day():
    db = get_db()
    # Get notes from last 24h
    # For now, just get all notes
    rows = list(db["notes"].rows)
    # Filter out archived/done notes for the daily briefing
    active_rows = [r for r in rows if not r.get("is_archived") and not r.get("is_done")]
    
    if not active_rows:
        return {"summary": "No active notes to summarize."}
    
    notes_text = "\n".join([f"- [{row['category']}] {row['content']} (by {row['author']})" for row in active_rows])
    summary = summarizer.summarize(notes_text)
    return {"summary": summary}

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    db = get_db()
    db["notes"].delete(note_id)
    return {"status": "deleted"}

class NoteUpdate(BaseModel):
    is_archived: Optional[bool] = None
    is_done: Optional[bool] = None

@app.patch("/notes/{note_id}")
def update_note(note_id: int, update: NoteUpdate):
    db = get_db()
    data = {}
    if update.is_archived is not None:
        data["is_archived"] = 1 if update.is_archived else 0
    if update.is_done is not None:
        data["is_done"] = 1 if update.is_done else 0
        
    if data:
        db["notes"].update(note_id, data)
    return {"status": "updated"}

# Voice Transcriber
from agents.transcriber import TranscriberAgent
import shutil
import os
from fastapi import UploadFile, File

# Lazy load/Global instance
transcriber = None

@app.post("/voice/transcribe")
def transcribe_voice(file: UploadFile = File(...)):
    global transcriber
    if transcriber is None:
        transcriber = TranscriberAgent()
    
    # Save temp file
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        text = transcriber.transcribe(temp_filename)
        return {"text": text}
    finally:
        # Cleanup
        if os.path.exists(temp_filename):
            os.remove(temp_filename)


