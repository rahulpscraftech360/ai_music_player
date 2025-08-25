from deepgram import DeepgramClient, PrerecordedOptions
from typing import Optional, Tuple
import logging
from .base import STTProvider

logger = logging.getLogger(__name__)

class DeepgramSTT(STTProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = DeepgramClient(api_key)
        self.model = "nova-2"
    
    def transcribe(self, audio_file_path: str, language: Optional[str] = None) -> Tuple[str, str]:
        try:
            if not self.validate_audio_format(audio_file_path):
                raise ValueError(f"Unsupported audio format: {audio_file_path}")
            
            with open(audio_file_path, "rb") as audio_file:
                buffer_data = audio_file.read()
            
            options = PrerecordedOptions(
                model=self.model,
                smart_format=True,
                detect_language=True if not language else False,
                language=language if language else None,
                punctuate=True,
                diarize=False
            )
            
            response = self.client.listen.rest.v("1").transcribe_file(
                {"buffer": buffer_data},
                options
            )
            
            transcript = response.results.channels[0].alternatives[0].transcript
            
            if hasattr(response.results.channels[0].alternatives[0], 'languages'):
                detected_language = response.results.channels[0].alternatives[0].languages[0]
            else:
                detected_language = language if language else self.detect_language(transcript)
            
            logger.info(f"Deepgram transcription successful. Language: {detected_language}")
            return transcript, detected_language
            
        except Exception as e:
            logger.error(f"Deepgram STT transcription failed: {str(e)}")
            raise
    
    def transcribe_bytes(self, audio_bytes: bytes, format: str = 'wav', language: Optional[str] = None) -> Tuple[str, str]:
        try:
            options = PrerecordedOptions(
                model=self.model,
                smart_format=True,
                detect_language=True if not language else False,
                language=language if language else None,
                punctuate=True
            )
            
            response = self.client.listen.rest.v("1").transcribe_file(
                {"buffer": audio_bytes},
                options
            )
            
            transcript = response.results.channels[0].alternatives[0].transcript
            
            if hasattr(response.results.channels[0].alternatives[0], 'languages'):
                detected_language = response.results.channels[0].alternatives[0].languages[0]
            else:
                detected_language = language if language else self.detect_language(transcript)
            
            return transcript, detected_language
            
        except Exception as e:
            logger.error(f"Deepgram STT bytes transcription failed: {str(e)}")
            raise