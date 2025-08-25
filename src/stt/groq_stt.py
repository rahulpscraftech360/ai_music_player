from groq import Groq
from typing import Optional, Tuple
import logging
from pathlib import Path
from .base import STTProvider
import tempfile
import os

logger = logging.getLogger(__name__)

class GroqSTT(STTProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = Groq(api_key=api_key)
        self.model = "whisper-large-v3-turbo"  # Groq's Whisper model
        
    def transcribe(self, audio_file_path: str, language: Optional[str] = None) -> Tuple[str, str]:
        try:
            if not self.validate_audio_format(audio_file_path):
                raise ValueError(f"Unsupported audio format: {audio_file_path}")
            
            with open(audio_file_path, "rb") as audio_file:
                # Groq's Whisper transcription
                transcription = self.client.audio.transcriptions.create(
                    model=self.model,
                    file=audio_file,
                    language=language,  # Optional language hint
                    response_format="verbose_json"
                )
                
                transcript = transcription.text
                detected_language = transcription.language if hasattr(transcription, 'language') else self.detect_language(transcript)
                
                logger.info(f"Groq Whisper transcription successful. Language: {detected_language}")
                return transcript, detected_language
                
        except Exception as e:
            logger.error(f"Groq STT transcription failed: {str(e)}")
            raise
    
    def transcribe_bytes(self, audio_bytes: bytes, format: str = 'wav', language: Optional[str] = None) -> Tuple[str, str]:
        try:
            # Create a temporary file for the audio bytes
            with tempfile.NamedTemporaryFile(suffix=f'.{format}', delete=False) as tmp_file:
                tmp_file.write(audio_bytes)
                tmp_file_path = tmp_file.name
            
            try:
                # Use the file-based transcribe method
                result = self.transcribe(tmp_file_path, language)
                return result
            finally:
                # Clean up the temporary file
                os.unlink(tmp_file_path)
                
        except Exception as e:
            logger.error(f"Groq STT bytes transcription failed: {str(e)}")
            raise
    
    def set_model(self, model: str):
        """
        Set the Groq Whisper model to use.
        Available models:
        - whisper-large-v3-turbo (fastest, recommended)
        - whisper-large-v3
        - distil-whisper-large-v3-en (English only, faster)
        """
        self.model = model
        logger.info(f"Groq STT model set to: {model}")