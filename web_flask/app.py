from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

# Backend API URL (defaulting to local)
API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")

@app.context_processor
def inject_globals():
    return {
        'api_url': API_URL
    }

@app.route('/')
def index():
    # Fetch notes from backend to render initial state
    try:
        response = requests.get(f"{API_URL}/notes")
        notes = response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error fetching notes: {e}")
        notes = []
        
    return render_template('index.html', notes=notes)

@app.route('/archive')
def archive_view():
    try:
        response = requests.get(f"{API_URL}/notes/archive")
        notes = response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error fetching archive: {e}")
        notes = []
    return render_template('archive.html', notes=notes)

# Proxy endpoints if needed, generic proxy for HTMX convenience
@app.route('/proxy/notes', methods=['POST'])
def create_note():
    if request.is_json:
        data = request.json
    else:
        data = request.form
    # Adapt form data to JSON for the API
    content = data.get("content")
    category = "General"
    
    # 1. Attempt Auto-Categorization
    try:
        # Increased timeout to 10s for slower local LLMs
        cat_resp = requests.post(f"{API_URL}/categorize", json={"content": content}, timeout=10) 
        if cat_resp.status_code == 200:
            category = cat_resp.json().get("category", "General")
    except Exception as e:
        print(f"Categorization failed: {e}") 

    # 2. Create Note
    payload = {
        "content": content,
        "author": data.get("author", "Guest"),
        "category": category, 
        "is_reminder": False 
    }
    
    try:
        requests.post(f"{API_URL}/notes", json=payload)
    except Exception as e:
        print(f"Error creating note: {e}")
        return "Error", 500

    # Return the updated list or just the new card?
    # For HTMX pattern, usually we return the new list or append the new item.
    # Let's re-fetch the list for simplicity in this step
    # Fetch updated list (since we don't have the new note object from response)
    response = requests.get(f"{API_URL}/notes")
    notes = response.json() if response.status_code == 200 else []
    
    return render_template('partials/notes_grid.html', notes=notes) 

@app.route('/proxy/transcribe', methods=['POST'])
def proxy_transcribe():
    # Forward file to backend
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    try:
        # Backend expects 'file' in multipart/form-data
        files = {'file': (file.filename, file.stream, file.content_type)}
        response = requests.post(f"{API_URL}/voice/transcribe", files=files)
        
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": "Backend failed"}), 500
            
    except Exception as e:
        print(f"Error proxying audio: {e}")
        return jsonify({"error": str(e)}), 500 

@app.route('/proxy/summary', methods=['GET'])
def proxy_summary():
    try:
        response = requests.post(f"{API_URL}/summarize/day")
        if response.status_code == 200:
            summary = response.json().get("summary", "No summary available.")
            return render_template('partials/summary.html', summary=summary)
        return "Failed to fetch summary", 500
    except Exception as e:
        print(f"Error fetching summary: {e}")
        return "Backend Offline", 500 

@app.route('/proxy/notes/<int:note_id>', methods=['DELETE'])
def proxy_delete_note(note_id):
    try:
        requests.delete(f"{API_URL}/notes/{note_id}")
        return "", 200 # HTMX delete swap
    except Exception as e:
        print(f"Error deleting note: {e}")
        return "Error", 500

@app.route('/proxy/notes/<int:note_id>/archive', methods=['PATCH'])
def proxy_archive_note(note_id):
    try:
        requests.patch(f"{API_URL}/notes/{note_id}", json={"is_archived": True})
        return "", 200 # Remove card from view
    except Exception as e:
        print(f"Error archiving note: {e}")
        return "Error", 500

@app.route('/proxy/notes/<int:note_id>/done', methods=['PATCH'])
def proxy_done_note(note_id):
    try:
        # For "Done", we might want to keep it detailed or remove it. 
        # User asked for "mark done". Usually means visually checking it off or archiving.
        # Let's archive it effectively (remove from board) but mark as done.
        requests.patch(f"{API_URL}/notes/{note_id}", json={"is_done": True, "is_archived": True})
        # If we wanted to keep it and strike-through, we would return a re-rendered card.
        # But "removing from board" is cleaner for a Message Board.
        return "", 200 
    except Exception as e:
        print(f"Error marking done: {e}")
        return "Error", 500 

if __name__ == '__main__':
    app.run(port=5000, debug=True)
