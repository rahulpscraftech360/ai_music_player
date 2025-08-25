import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional, Dict, Any

load_dotenv()

class Config:
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.deepgram_api_key = os.getenv('DEEPGRAM_API_KEY')
        self.elevenlabs_api_key = os.getenv('ELEVENLABS_API_KEY')
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        
        self.stt_provider = os.getenv('STT_PROVIDER', 'openai').lower()
        self.llm_provider = os.getenv('LLM_PROVIDER', 'openai').lower()
        self.default_language = os.getenv('DEFAULT_LANGUAGE', 'en')
        
        self.music_directory = Path(os.getenv('MUSIC_DIRECTORY', 'music'))
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        
        self.flask_host = os.getenv('FLASK_HOST', '0.0.0.0')
        self.flask_port = int(os.getenv('FLASK_PORT', 5000))
        self.flask_debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
        
        self.supported_audio_formats = ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a']
        self.supported_languages = {
            'en': 'English',
            'hi': 'Hindi',
            'kn': 'Kannada',
            'ta': 'Tamil',
            'te': 'Telugu',
            'ml': 'Malayalam'
        }
    
    def get_api_key(self, provider: str) -> Optional[str]:
        api_keys = {
            'openai': self.openai_api_key,
            'deepgram': self.deepgram_api_key,
            'elevenlabs': self.elevenlabs_api_key,
            'google': self.google_api_key,
            'anthropic': self.anthropic_api_key,
            'groq': self.groq_api_key
        }
        return api_keys.get(provider)
    
    def validate(self) -> Dict[str, bool]:
        validation = {
            'stt_configured': False,
            'llm_configured': False,
            'music_directory_exists': False
        }
        
        if self.stt_provider == 'openai' and self.openai_api_key:
            validation['stt_configured'] = True
        elif self.stt_provider == 'deepgram' and self.deepgram_api_key:
            validation['stt_configured'] = True
        elif self.stt_provider == 'elevenlabs' and self.elevenlabs_api_key:
            validation['stt_configured'] = True
        elif self.stt_provider == 'groq' and self.groq_api_key:
            validation['stt_configured'] = True
        
        if self.llm_provider == 'openai' and self.openai_api_key:
            validation['llm_configured'] = True
        elif self.llm_provider == 'google' and self.google_api_key:
            validation['llm_configured'] = True
        elif self.llm_provider == 'anthropic' and self.anthropic_api_key:
            validation['llm_configured'] = True
        elif self.llm_provider == 'groq' and self.groq_api_key:
            validation['llm_configured'] = True
        
        validation['music_directory_exists'] = self.music_directory.exists()
        
        return validation

config = Config()