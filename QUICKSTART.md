# Quick Start Guide

## Prerequisites
- Python 3.8+
- Virtual environment activated
- Groq API key from [console.groq.com](https://console.groq.com)

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Your `.env` file is already configured with:**
   - Groq API key for both STT and LLM
   - Default settings for music playback

## Running the Application

### Option 1: Web Interface (Recommended)
```bash
# Activate virtual environment first
venv\Scripts\activate

# Then start the web server
python src/web/app.py
```
Then open your browser to: **http://localhost:5000**

**Important:** 
- Use `http://localhost:5000` NOT `file://` to access the page
- Chrome/Edge will allow microphone access on localhost
- Click "Allow" when prompted for microphone permission

### Option 2: Command Line Interface
```bash
# Activate virtual environment first
venv\Scripts\activate

# Then start CLI
python src/main.py
```

Interactive commands:
- `record 5` - Record for 5 seconds
- `play "Tum Hi Ho" hi` - Play a Hindi song
- `search khula` - Search for songs
- `pause`, `resume`, `stop` - Control playback
- `volume 50` - Set volume to 50%
- `quit` - Exit

### Option 3: Batch Scripts (Windows)
- Double-click `start_web.bat` for web interface
- Double-click `start_cli.bat` for command line

## Adding Music Files

1. Add MP3 files to language folders:
   ```
   music/
     Hindi/
       Tum_Hi_Ho.mp3
       Khula_Aasman.mp3
   ```

2. The metadata.json files are already configured with song mappings

## Testing Voice Commands

### In Any Language:
- **Hindi:** "तुम ही हो बजाओ" (Play Tum Hi Ho)
- **English:** "Play Shape of You"
- **Spanish:** "Toca Despacito"

### Via Web Interface:
1. Click the microphone button
2. Speak your command
3. Wait for processing
4. Music plays automatically

## Troubleshooting

### Microphone Not Working in Browser:
1. Make sure you're accessing via `http://localhost:5000`
2. NOT via `file:///D:/ai_music_player/...`
3. Allow microphone permission when prompted
4. Check Windows Settings > Privacy > Microphone

### No Songs Playing:
1. Ensure MP3 files exist in music folders
2. Check metadata.json has correct filename mappings
3. View logs in `logs/` folder for errors

### API Errors:
1. Verify Groq API key is valid
2. Check internet connection
3. Monitor API usage at console.groq.com

## Features

- **Voice Recognition:** Powered by Groq's ultra-fast Whisper
- **Language Understanding:** Groq LLMs process commands in any language
- **Smart Matching:** Fuzzy search finds songs even with spelling variations
- **Web UI:** Beautiful interface with real-time audio visualization

## Support

Check logs in `logs/` folder for detailed error messages.
The application uses Groq for both STT and LLM for fastest response times.