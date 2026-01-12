from flask import Blueprint, render_template, request, jsonify
from app.services.note_service import NoteService
from app.services.ai_service import AIService
from app.services.apple_reminders import AppleRemindersService
import threading

bp = Blueprint('main', __name__)
note_service = NoteService()
ai_service = AIService()
reminders_service = AppleRemindersService()

@bp.route('/')
def index():
    notes = note_service.get_active_notes()
    return render_template('index.html', notes=notes)

@bp.route('/archive')
def archive_view():
    notes = note_service.get_archived_notes()
    return render_template('archive.html', notes=notes)

# Actions (Formerly Proxy)
@bp.route('/notes', methods=['POST'])
def create_note():
    # Handle JSON or Form
    if request.is_json:
        data = request.json
    else:
        # HTMX forms send request.form
        data = request.form
        
    content = data.get("content")
    author = data.get("author", "Guest")
    
    # 1. Categorize
    try:
        category = ai_service.categorize(content)
    except Exception as e:
        print(f"Categorization error: {e}")
        category = "General"

    # 2. Create
    # Flask-HTMX pattern: we need to render the updated grid or append the card.
    # index.html currently expects hx-swap="outerHTML" target="#notes-grid".
    # So we return the partial 'partials/notes_grid.html' with updated notes.
    # Ideally, we should just append, but re-rendering grid is what web_flask did.
    
    note_service.create_note(content, author, category)

    # Return updated list
    notes = note_service.get_active_notes()
    grid_html = render_template('partials/notes_grid.html', notes=notes)
    
    # Append OOB count
    count_html = f'<p class="text-gray-500" id="active-note-count" hx-swap-oob="true">You have {len(notes)} notes on the board today.</p>'
    
    return grid_html + count_html

@bp.route('/transcribe', methods=['POST'])
def transcribe():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    try:
        text = ai_service.transcribe(file)
        return jsonify({"text": text})
    except Exception as e:
        print(f"Transcription error: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route('/summary', methods=['GET'])
def get_summary():
    # HTMX request
    notes = note_service.get_notes_for_summary()
    summary = ai_service.summarize(notes)
    
    # Identify notes to migrate (Shopping/Reminder)
    migratable_ids = [n['id'] for n in notes if n.get('category') in ['Shopping', 'Reminder']]
    
    # Convert list to comma-separated string
    migratable_ids_str = ",".join(map(str, migratable_ids))
    
    # Prepare JSON payload for Client-Side Shortcuts Sync
    import json
    sync_data = reminders_service.parse_summary_to_dict(summary)
    sync_payload = json.dumps(sync_data)
    
    return render_template('partials/summary.html', summary=summary, migratable_ids=migratable_ids_str, sync_payload=sync_payload)

@bp.route('/sync_reminders', methods=['POST'])
def sync_reminders():
    summary_text = request.form.get("summary_text", "")
    migratable_ids_str = request.form.get("migratable_ids", "")
    
    if summary_text:
        threading.Thread(target=reminders_service.parse_and_sync, args=(summary_text,)).start()
        
    # Mark migrated notes as done
    if migratable_ids_str:
        try:
            # Parse IDs
            ids = [int(x) for x in migratable_ids_str.split(",") if x.strip()]
            note_service.bulk_mark_done(ids)
        except Exception as e:
            print(f"Error marking notes as done: {e}")
            
    # Return updated list and OOB count
    notes = note_service.get_active_notes()
    grid_html = render_template('partials/notes_grid.html', notes=notes)
    
    # Append OOB count
    count_html = f'<p class="text-gray-500" id="active-note-count" hx-swap-oob="true">You have {len(notes)} notes on the board today.</p>'
    
    return grid_html + count_html

@bp.route('/notes/<int:note_id>/done', methods=['PATCH'])
def done_note(note_id):
    note_service.update_note(note_id, {"is_done": True, "is_archived": True})
    return get_note_count_oob()

def get_note_count_oob():
    notes = note_service.get_active_notes()
    count = len(notes)
    # HTMX Out-Of-Band Swap
    return f'<p class="text-gray-500" id="active-note-count" hx-swap-oob="true">You have {count} notes on the board today.</p>'

@bp.route('/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    note_service.delete_note(note_id)
    return get_note_count_oob()

@bp.route('/notes/<int:note_id>/archive', methods=['PATCH'])
def archive_note(note_id):
    note_service.update_note(note_id, {"is_archived": True})
    return get_note_count_oob()
