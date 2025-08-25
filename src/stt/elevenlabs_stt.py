import requests
from typing import Optional, Tuple
import logging
from .base import STTProvider

logger = logging.getLogger(__name__)

class ElevenLabsSTT(STTProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.api_key = api_key
        self.base_url = "https://api.elevenlabs.io/v1"
    
    def transcribe(self, audio_file_path: str, language: Optional[str] = None) -> Tuple[str, str]:
        try:
            if not self.validate_audio_format(audio_file_path):
                raise ValueError(f"Unsupported audio format: {audio_file_path}")
            
            # Using the Speech-to-Text endpoint (Scribe)
            url = f"{self.base_url}/speech-to-text"
            headers = {
                "xi-api-key": self.api_key
            }
            
            with open(audio_file_path, "rb") as audio_file:
                files = {"file": audio_file}
                
                # Speech-to-Text API parameters  
                data = {
                    "model_id": "scribe_v1"  # Scribe model
                }
                if language:
                    # Use ISO language codes
                    data["language_code"] = language
                
                response = requests.post(url, headers=headers, files=files, data=data)
                response.raise_for_status()
                
                result = response.json()
                # ElevenLabs returns 'transcription' field
                transcript = result.get("transcription", result.get("text", ""))
                detected_language = result.get("language_code", result.get("language", language if language else self.detect_language(transcript)))
                
                logger.info(f"ElevenLabs transcription successful. Language: {detected_language}")
                return transcript, detected_language
                
        except Exception as e:
            logger.error(f"ElevenLabs STT transcription failed: {str(e)}")
            raise
    
    def transcribe_bytes(self, audio_bytes: bytes, format: str = 'wav', language: Optional[str] = None) -> Tuple[str, str]:
        try:
            # Using the Speech-to-Text endpoint (Scribe)
            url = f"{self.base_url}/speech-to-text"
            headers = {
                "xi-api-key": self.api_key
            }
            
            files = {"file": (f"audio.{format}", audio_bytes, f"audio/{format}")}
            
            # Speech-to-Text API parameters
            data = {
                "model_id": "scribe_v1"  # Scribe model
            }
            if language:
                # Use ISO language codes
                data["language_code"] = language
            
            response = requests.post(url, headers=headers, files=files, data=data)
            response.raise_for_status()
            
            result = response.json()
            # ElevenLabs returns 'transcription' field
            transcript = result.get("transcription", result.get("text", ""))
            detected_language = result.get("language_code", result.get("language", language if language else self.detect_language(transcript)))
            
            logger.info(f"ElevenLabs transcription successful. Language: {detected_language}")
            return transcript, detected_language
            
        except Exception as e:
            logger.error(f"ElevenLabs STT bytes transcription failed: {str(e)}")
            raise