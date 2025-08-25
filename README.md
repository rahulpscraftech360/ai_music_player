# Multilingual AI Music Player

A voice-driven multilingual music player that uses Speech-to-Text (STT) and Large Language Models (LLMs) with function calling to play music in any language.

## Features

- **Multilingual Voice Commands**: Speak in any language to control your music
- **Multiple STT Providers**: Support for OpenAI Whisper, Deepgram Nova-3, ElevenLabs Scribe, and Groq Whisper
- **LLM Function Calling**: Integrates with OpenAI GPT-4, Google Gemini, Anthropic Claude, and Groq models
- **Smart Music Matching**: Fuzzy matching for song names across different scripts and romanizations
- **Web Interface**: Beautiful, responsive web UI with real-time voice recording
- **Music Upload**: Easy web interface to add new songs with metadata
- **South Indian Languages**: Full support for Kannada, Tamil, Telugu, Malayalam along with Hindi and English

## Architecture

```
User Voice → STT → Language Detection → LLM Processing → Function Calling → Music Lookup → Audio Playback
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai_music_player
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Add your music files to the appropriate language folders:
```
music/
  Hindi/
    Khula_Aasman.mp3
  English/
    Shape_of_You.mp3
  Spanish/
    Despacito.mp3
```

## Configuration

Edit `.env` file with your API keys:

```env
# API Keys
OPENAI_API_KEY=your_key_here
DEEPGRAM_API_KEY=your_key_here
ELEVENLABS_API_KEY=your_key_here
GOOGLE_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
GROQ_API_KEY=your_key_here

# Configuration
STT_PROVIDER=groq  # Options: openai, deepgram, elevenlabs, groq
LLM_PROVIDER=groq  # Options: openai, google, anthropic, groq
```

## Usage

### Command Line Interface

```bash
# Interactive mode
python src/main.py

# Record and process voice command
python src/main.py --record 5

# Process audio file
python src/main.py --file audio.wav

# Search for songs
python src/main.py --search "khula"

# Play specific song
python src/main.py --play "Despacito" --language es
```

### Web Interface

```bash
# Start the web server
python src/web/app.py

# Open browser to http://localhost:5000
```

### Interactive Commands

When running in interactive mode:
- `record <seconds>` - Record voice for N seconds
- `play <song> <language>` - Play a specific song
- `search <query>` - Search the music library
- `pause/resume/stop` - Control playback
- `volume <0-100>` - Set volume level
- `status` - Get player status
- `quit` - Exit application

## Music Library Structure

### File Organization
```
music/
├── English/
│   ├── metadata.json
│   └── Shape_of_You.mp3
├── Hindi/
│   ├── metadata.json
│   └── Tum_Hi_Ho.mp3
├── Kannada/
│   ├── metadata.json
│   └── Singaravva.mp3
├── Tamil/
│   ├── metadata.json
│   └── Mustafa_Mustafa.mp3
├── Telugu/
│   ├── metadata.json
│   └── Butta_Bomma.mp3
└── Malayalam/
    ├── metadata.json
    └── Jimmikki_Kammal.mp3
```

### Metadata Format
```json
{
  "खुला आसमान": {
    "romanized": "Khula Aasman",
    "filename": "Khula_Aasman.mp3",
    "alternatives": ["Khula Asmaan", "Open Sky"]
  }
}
```

## API Endpoints

### Voice Processing
- `POST /api/process_voice` - Process voice command
- `POST /api/play` - Play a specific song
- `GET /api/search?q=<query>` - Search music library

### Player Control
- `POST /api/control` - Pause/resume/stop playback
- `POST /api/volume` - Set volume level
- `GET /api/status` - Get player status
- `GET /api/library` - Get full music library

## Supported Languages

The system supports automatic language detection for:
- **English**
- **Hindi** (हिन्दी) - Devanagari script
- **Kannada** (ಕನ್ನಡ) - Kannada script
- **Tamil** (தமிழ்) - Tamil script
- **Telugu** (తెలుగు) - Telugu script
- **Malayalam** (മലയാളം) - Malayalam script

## STT Provider Details

### OpenAI Whisper
- Model: whisper-1
- 90+ languages supported
- Automatic language detection
- High accuracy for diverse accents

### Deepgram Nova-3
- Real-time transcription
- 100+ languages
- WebSocket support
- Low latency

### ElevenLabs Scribe
- Model: scribe_v1
- 99+ languages
- Word-level timestamps
- Speaker diarization

### Groq Whisper
- Models: whisper-large-v3-turbo, whisper-large-v3, distil-whisper-large-v3-en
- Ultra-fast inference (up to 10x faster than OpenAI)
- 90+ languages supported
- Automatic language detection
- High accuracy with low latency

## LLM Provider Details

### OpenAI GPT-4
- Function calling support
- Multilingual understanding
- Context-aware responses

### Google Gemini
- Native function declarations
- Real-time processing
- Multilingual capabilities

### Anthropic Claude
- Tool calling support
- Strong multilingual understanding
- Structured output

### Groq LLMs
- Models: Mixtral-8x7b, Llama 3.3 70B, Llama 3.1 70B/8B, Gemma 7B/9B
- Ultra-fast inference speeds (up to 10x faster)
- JSON-based function calling
- Multilingual support
- Low latency responses

## Troubleshooting

### Common Issues

1. **No audio input detected**
   - Check microphone permissions
   - Ensure PyAudio is properly installed
   - On macOS: `brew install portaudio`

2. **Songs not found**
   - Verify metadata.json files are properly formatted
   - Check file paths and naming conventions
   - Ensure language directories match configuration

3. **API errors**
   - Verify API keys in .env file
   - Check API rate limits
   - Ensure proper internet connection

## Development

### Project Structure
```
src/
├── stt/          # Speech-to-Text providers
├── llm/          # Language Model providers
├── music/        # Music metadata and lookup
├── audio/        # Audio playback and recording
├── web/          # Web interface
├── config/       # Configuration management
└── main.py       # Main application
```

### Adding New Languages

1. Create language directory in `music/`
2. Add metadata.json with song mappings
3. Update config.py with language code
4. Add language detection pattern in base.py

### Adding New Providers

1. Create provider class inheriting from base class
2. Implement required methods
3. Register in provider factory function
4. Update configuration options

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit pull requests.

## Acknowledgments

- OpenAI for Whisper and GPT-4
- Deepgram for Nova-3 STT
- ElevenLabs for Scribe STT
- Google for Gemini
- Anthropic for Claude