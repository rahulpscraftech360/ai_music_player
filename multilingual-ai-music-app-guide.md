# Multilingual AI Music App: Architecture, Setup, and Implementation Guide

---

## Table of Contents
1. Overview
2. STT Integration: Model Options & Setup
3. LLM Selection & Multilingual Function Calling
4. File Naming and Music Organization
5. Application Pipeline Architecture
6. Implementation Strategies
   - STT
   - LLM Function Calling
   - File Lookup & Fuzzy Matching
   - Prompt & Translation Engineering
7. Best Practices & Recommendations
8. Appendix: Code Samples

---

## 1. Overview

This document guides developers in building a multilingual voice-driven AI music app. Users speak requests (in any language), voice is transcribed, LLM interprets and triggers play_music, and music files are matched and played—even when filenames differ in script or spelling. Choose between three industry-leading STT models and top LLMs for robust multilingual support.

## 2. STT Integration: Model Options & Setup

### Supported STT Models
- **OpenAI Whisper Large-v3 Turbo**
  - Robust multilingual transcription, 90+ languages
  - Strong accent and noise resilience
  - API endpoint: `/v1/audio/transcriptions` (OpenAI)
- **Deepgram Nova-3**
  - Real-time, highly accurate STT for 100+ languages
  - WebSocket and REST API support
  - SDKs: Python, Node.js
- **ElevenLabs Scribe**
  - Benchmark-leading accuracy in 99+ languages
  - API returns word-level timestamps, speaker diarization
  - REST API, integrates with n8n workflows

#### Example: OpenAI Whisper API (Python)
```python
import requests
url = "https://api.openai.com/v1/audio/transcriptions"
headers = {"Authorization": "Bearer YOUR_API_KEY"}
files = {"file": open("audio.mp3", "rb")}
data = {"model": "whisper-1", "language": "auto"}
response = requests.post(url, headers=headers, files=files, data=data)
print(response.json())
```

#### Example: Deepgram Nova-3 SDK (Python)
```python
from deepgram import DeepgramClient
client = DeepgramClient("YOUR_API_KEY")
response = client.listen.rest.v("1").transcribe_file(
    source=open("audio.wav", "rb"),
    options={"model": "nova-3"}
)
print(response)
```

#### Example: ElevenLabs Scribe API
- Use model ID `scribe_v1`
- REST API or n8n node configuration

---

## 3. LLM Selection & Multilingual Function Calling

### Recommended LLMs
- **OpenAI GPT-4/4o/5**: Market-leading multilingual understanding, function calling via OpenAI API
- **Google Gemini 2.5**: Multilingual, real-time function calling in Firebase/Vertex AI[59][61][65]
- **Anthropic Claude 3.5**: Multilingual, tool calling via structured schemas (see Composio or ClaudeTools)[15][62]

#### Function Calling Setup Example (OpenAI GPT-4 API)
```python
functions = [
  {
    "name": "play_music",
    "description": "Play a song from the user's music folder",
    "parameters": {
      "type": "object",
      "properties": {
        "song": {"type": "string", "description": "Song name"},
        "language": {"type": "string", "description": "Song language"}
      },
      "required": ["song", "language"]
    }
  }
]
llm_response = openai.ChatCompletion.create(
  model="gpt-4o",
  messages=[{"role": "user", "content": user_input}],
  functions=functions
)
```

#### Gemini API Function Declarations (Python)
```python
from google.genai import types
client = genai.Client()
tools = types.Tool(function_declarations=[play_music_declaration])
config = types.GenerateContentConfig(tools=[tools])
contents = [types.Content(role="user", parts=[types.Part(text="Play 'Khula Aasman' in Hindi")])]
response = client.models.generate_content(model="gemini-2.5-flash", contents=contents, config=config)
print(response.candidates[0].content.parts[0].function_call)
```

### Multilingual Function Calling Enhancements
#### Prompt Engineering Techniques
- **Specify both function schema and sample calls in target languages**
- **Add translation pipeline:**
  
  _If user speaks non-English, auto-translates request to English for LLM function matching, preserving arguments in both scripts when possible._
- **Never translate function names; only arguments**[6]

Example Prompt:
```
You are a multilingual assistant. Detect user language, extract song title, and call play_music. If song is not in Latin script, include both original and romanized in function arguments.
```

---

## 4. File Naming and Music Organization

### Romanization & Metadata Mapping
- Always _store_ music files with romanized (Latin letters) filenames for cross-platform compatibility
- Maintain a mapping file (e.g., `metadata.json`) linking original script titles, romanized versions, and filename

Example `metadata.json`:
```json
{
  "hindi": {
    "खुला आसमान": {
      "romanized": "Khula Aasman",
      "filename": "Khula_Aasman.mp3",
      "alternatives": ["Khula Asmaan", "Khula_Aasman"]
    }
  }
}
```

### Directory Structure Example
```
/music/
  /Hindi/
    metadata.json
    Khula_Aasman.mp3
  /Spanish/
    metadata.json
    Despacito.mp3
```

---

## 5. Application Pipeline Architecture

### Full Pipeline
1. **STT transcribes audio, detects language**
2. **LLM processes transcript, extracts song name, triggers play_music**
3. **File lookup module matches song in metadata (by original or romanized name)**
4. **File system plays song file**

---

## 6. Implementation Strategies

### STT Processing
- Use selected model's auto language detection
- Output transcript and detected language code

### LLM Function Calling
- Always provide function declaration/schema to LLM, including argument details and examples in multiple languages
- Trigger play_music with both original and romanized names if needed
- Use translation pipeline if LLM is English-biased

### File Lookup & Fuzzy Matching
- Load mapping file for target language
- Match request:
  1. Exact match in original script
  2. Fuzzy match against romanized title and known alternatives
- Return correct filename for playback

#### Example Code (File Lookup)
```python
def find_music_file(song_request, language, metadata):
    # Exact original script match
    if song_request in metadata[language]:
        return metadata[language][song_request]['filename']
    # Fuzzy search romanized
    for orig, data in metadata[language].items():
        if fuzz.ratio(song_request, data['romanized']) > 80:
            return data['filename']
        for alt in data.get('alternatives', []):
            if fuzz.ratio(song_request, alt) > 80:
                return data['filename']
    return None
```

### Prompt & Translation Engineering
- Always instruct LLM not to translate function names
- If user request is in non-English, auto-translate for LLM, preserving arguments, then translate output as needed
- Example pipeline:
  1. STT transcribes and detects language
  2. If not English, request translation of transcript for LLM
  3. Pass to function-calling LLM with appropriate prompt

---

## 7. Best Practices & Recommendations
- Choose STT model based on target user base (Whisper for broad, ElevenLabs for high accuracy, Deepgram for real-time)
- Always use Latin-based file names and a language/romanization mapping for cross-language compatibility
- Apply fuzzy matching for user queries, expect spelling variations and code-switching
- Structure LLM prompts and function declarations for multilingual context and argument handling
- Cache successful matches and preferences for improved user experience

---

## 8. Appendix: Code Samples
- API integration for Whisper, Deepgram, ElevenLabs
- Function calling schema examples for GPT-4, Gemini, Claude
- Sample mapping file format and fuzzy matching code

---

## End of Document