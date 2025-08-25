from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
import os
import base64
import json
from pathlib import Path
from werkzeug.utils import secure_filename

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import config
from main import MusicAssistant

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

assistant = None

def get_assistant():
    global assistant
    if assistant is None:
        assistant = MusicAssistant()
    return assistant

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload')
def upload_page():
    return render_template('upload.html')

@app.route('/api/process_voice', methods=['POST'])
def process_voice():
    try:
        data = request.json
        audio_data = data.get('audio')
        
        if not audio_data:
            return jsonify({"success": False, "error": "No audio data provided"}), 400
        
        audio_bytes = base64.b64decode(audio_data.split(',')[1] if ',' in audio_data else audio_data)
        
        assistant = get_assistant()
        result = assistant.process_voice_command(audio_bytes=audio_bytes)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_music():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({"success": False, "error": "No query provided"}), 400
        
        assistant = get_assistant()
        results = assistant.search_music(query)
        
        return jsonify({"success": True, "results": results})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/play', methods=['POST'])
def play_music():
    try:
        data = request.json
        song_name = data.get('song')
        language = data.get('language', 'en')
        
        if not song_name:
            return jsonify({"success": False, "error": "No song name provided"}), 400
        
        assistant = get_assistant()
        success = assistant.play_by_name(song_name, language)
        
        return jsonify({"success": success})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/control', methods=['POST'])
def control_playback():
    try:
        data = request.json
        action = data.get('action')
        
        if action not in ['pause', 'resume', 'stop']:
            return jsonify({"success": False, "error": "Invalid action"}), 400
        
        assistant = get_assistant()
        success = assistant.control_playback(action)
        
        return jsonify({"success": success})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/volume', methods=['POST'])
def set_volume():
    try:
        data = request.json
        volume = data.get('volume')
        
        if volume is None or not (0 <= volume <= 100):
            return jsonify({"success": False, "error": "Invalid volume"}), 400
        
        assistant = get_assistant()
        success = assistant.set_volume(volume / 100)
        
        return jsonify({"success": success})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    try:
        assistant = get_assistant()
        status = assistant.get_player_status()
        
        return jsonify({"success": True, "status": status})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/library', methods=['GET'])
def get_library():
    try:
        assistant = get_assistant()
        songs = assistant.music_lookup.metadata.get_all_songs()
        
        return jsonify({"success": True, "songs": songs})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/upload', methods=['POST'])
def upload_music():
    try:
        # Check if file is present
        if 'musicFile' not in request.files:
            return jsonify({"success": False, "error": "No file provided"}), 400
        
        file = request.files['musicFile']
        if file.filename == '':
            return jsonify({"success": False, "error": "No file selected"}), 400
        
        # Get form data
        language = request.form.get('language')
        original_name = request.form.get('originalName')
        romanized = request.form.get('romanized')
        artist = request.form.get('artist', '')
        alternatives_json = request.form.get('alternatives', '[]')
        
        # Validate required fields
        if not all([language, original_name, romanized]):
            return jsonify({"success": False, "error": "Missing required fields"}), 400
        
        # Parse alternatives
        try:
            alternatives = json.loads(alternatives_json)
        except:
            alternatives = []
        
        # Validate file extension
        allowed_extensions = {'.mp3', '.wav', '.flac', '.m4a', '.ogg', '.aac'}
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in allowed_extensions:
            return jsonify({"success": False, "error": f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"}), 400
        
        # Create safe filename
        safe_filename = secure_filename(romanized.replace(' ', '_') + file_ext)
        
        # Get language directory
        assistant = get_assistant()
        lang_normalized = assistant.music_lookup.metadata._normalize_language(language)
        lang_dir = Path(config.music_directory) / lang_normalized.capitalize()
        
        # Create language directory if it doesn't exist
        lang_dir.mkdir(parents=True, exist_ok=True)
        
        # Save the file
        file_path = lang_dir / safe_filename
        file.save(str(file_path))
        
        # Add to metadata
        assistant.music_lookup.metadata.add_song(
            language=language,
            original_name=original_name,
            romanized=romanized,
            filename=safe_filename,
            alternatives=alternatives
        )
        
        # Add artist to alternatives if provided
        if artist:
            alternatives.append(f"{romanized} {artist}")
            alternatives.append(f"{artist} {romanized}")
        
        return jsonify({
            "success": True,
            "message": "Song uploaded successfully",
            "details": {
                "filename": safe_filename,
                "language": lang_normalized,
                "original": original_name,
                "romanized": romanized
            }
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(
        host=config.flask_host,
        port=config.flask_port,
        debug=config.flask_debug
    )