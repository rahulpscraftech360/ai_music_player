from .base import LLMProvider, MusicFunction
from .openai_llm import OpenAILLM
from .google_llm import GoogleLLM
from .anthropic_llm import AnthropicLLM
from .groq_llm import GroqLLM
from typing import Optional
import logging

logger = logging.getLogger(__name__)

def get_llm_provider(provider_name: str, api_key: str) -> Optional[LLMProvider]:
    providers = {
        'openai': OpenAILLM,
        'google': GoogleLLM,
        'anthropic': AnthropicLLM,
        'groq': GroqLLM
    }
    
    provider_class = providers.get(provider_name.lower())
    if provider_class:
        return provider_class(api_key)
    else:
        logger.error(f"Unknown LLM provider: {provider_name}")
        return None

__all__ = ['LLMProvider', 'MusicFunction', 'OpenAILLM', 'GoogleLLM', 'AnthropicLLM', 'GroqLLM', 'get_llm_provider']