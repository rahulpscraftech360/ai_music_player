from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class STTProvider(ABC):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.supported_formats = ['.mp3', '.wav', '.flac', '.m4a', '.ogg']
    
    @abstractmethod
    def transcribe(self, audio_file_path: str, language: Optional[str] = None) -> Tuple[str, str]:
        pass
    
    @abstractmethod
    def transcribe_bytes(self, audio_bytes: bytes, format: str = 'wav', language: Optional[str] = None) -> Tuple[str, str]:
        pass
    
    def validate_audio_format(self, file_path: str) -> bool:
        import os
        ext = os.path.splitext(file_path)[1].lower()
        return ext in self.supported_formats
    
    def detect_language(self, text: str) -> str:
        import re
        
        # Hindi - Devanagari script
        if re.search(r'[\u0900-\u097F]', text):
            return 'hi'
        # Tamil script
        elif re.search(r'[\u0B80-\u0BFF]', text):
            return 'ta'
        # Telugu script
        elif re.search(r'[\u0C00-\u0C7F]', text):
            return 'te'
        # Kannada script
        elif re.search(r'[\u0C80-\u0CFF]', text):
            return 'kn'
        # Malayalam script
        elif re.search(r'[\u0D00-\u0D7F]', text):
            return 'ml'
        # Default to English
        else:
            return 'en'