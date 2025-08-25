from .base import STTProvider
from .openai_stt import OpenAISTT
from .deepgram_stt import DeepgramSTT
from .elevenlabs_stt import ElevenLabsSTT
from .groq_stt import GroqSTT
from typing import Optional
import logging

logger = logging.getLogger(__name__)

def get_stt_provider(provider_name: str, api_key: str) -> Optional[STTProvider]:
    providers = {
        'openai': OpenAISTT,
        'deepgram': DeepgramSTT,
        'elevenlabs': ElevenLabsSTT,
        'groq': GroqSTT
    }
    
    provider_class = providers.get(provider_name.lower())
    if provider_class:
        return provider_class(api_key)
    else:
        logger.error(f"Unknown STT provider: {provider_name}")
        return None

__all__ = ['STTProvider', 'OpenAISTT', 'DeepgramSTT', 'ElevenLabsSTT', 'GroqSTT', 'get_stt_provider']