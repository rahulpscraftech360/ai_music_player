import openai
from typing import Optional, Tuple
import logging
from pathlib import Path
from .base import STTProvider

logger = logging.getLogger(__name__)

class OpenAISTT(STTProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        openai.api_key = api_key
        self.client = openai.OpenAI(api_key=api_key)
        self.model = "whisper-1"
    
    def transcribe(self, audio_file_path: str, language: Optional[str] = None) -> Tuple[str, str]:
        try:
            if not self.validate_audio_format(audio_file_path):
                raise ValueError(f"Unsupported audio format: {audio_file_path}")
            
            with open(audio_file_path, "rb") as audio_file:
                params = {
                    "model": self.model,
                    "file": audio_file,
                    "response_format": "verbose_json"
                }
                
                if language:
                    params["language"] = language
                
                response = self.client.audio.transcriptions.create(**params)
                
                transcript = response.text
                detected_language = response.language if hasattr(response, 'language') else self.detect_language(transcript)
                
                logger.info(f"Transcription successful. Language: {detected_language}")
                return transcript, detected_language
                
        except Exception as e:
            logger.error(f"OpenAI STT transcription failed: {str(e)}")
            raise
    
    def transcribe_bytes(self, audio_bytes: bytes, format: str = 'wav', language: Optional[str] = None) -> Tuple[str, str]:
        try:
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(suffix=f'.{format}', delete=False) as tmp_file:
                tmp_file.write(audio_bytes)
                tmp_file_path = tmp_file.name
            
            try:
                result = self.transcribe(tmp_file_path, language)
                return result
            finally:
                os.unlink(tmp_file_path)
                
        except Exception as e:
            logger.error(f"OpenAI STT bytes transcription failed: {str(e)}")
            raise