from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Tuple
import json
import logging

logger = logging.getLogger(__name__)

class MusicFunction:
    def __init__(self):
        self.name = "play_music"
        self.description = "Play a song from the user's music folder"
        self.parameters = {
            "type": "object",
            "properties": {
                "song": {
                    "type": "string",
                    "description": "Song name or title"
                },
                "artist": {
                    "type": "string",
                    "description": "Artist name (optional)"
                },
                "language": {
                    "type": "string",
                    "description": "Language of the song"
                },
                "romanized": {
                    "type": "string",
                    "description": "Romanized version of the song name"
                }
            },
            "required": ["song", "language"]
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }

class LLMProvider(ABC):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.music_function = MusicFunction()
        self.system_prompt = self._get_system_prompt()
    
    def _get_system_prompt(self) -> str:
        return """You are a multilingual music assistant supporting ONLY these languages:
- English (en)
- Hindi (hi)
- Kannada (kn)
- Tamil (ta)
- Telugu (te)
- Malayalam (ml)

Your task is to:
1. Understand user requests in any of these 6 languages
2. Extract song names, artists, and language information
3. Call the play_music function with appropriate parameters
4. IMPORTANT: Set language to one of: en, hi, kn, ta, te, ml

When you receive a request:
- Identify which of the 6 supported languages is being used
- Extract the song title
- Provide romanized version if needed
- Include artist if mentioned
- Call play_music function with correct language code

Examples:
- "Play Jimmikki Kammal" → play_music(song="Jimmikki Kammal", language="ml", romanized="Jimmikki Kammal")
- "तुम ही हो बजाओ" → play_music(song="तुम ही हो", language="hi", romanized="Tum Hi Ho")
- "Play Singaravva" → play_music(song="Singaravva", language="kn", romanized="Singaravva")
- "Mustafa song play" → play_music(song="Mustafa Mustafa", language="ta", romanized="Mustafa Mustafa")
- "Butta Bomma play" → play_music(song="Butta Bomma", language="te", romanized="Butta Bomma")
"""
    
    @abstractmethod
    def process_request(self, user_input: str, detected_language: str) -> Tuple[bool, Dict[str, Any]]:
        pass
    
    def parse_function_call(self, response: Any) -> Tuple[bool, Dict[str, Any]]:
        try:
            if hasattr(response, 'function_call'):
                return True, json.loads(response.function_call.arguments)
            elif isinstance(response, dict) and 'function_call' in response:
                return True, response['function_call']['arguments']
            return False, {}
        except Exception as e:
            logger.error(f"Failed to parse function call: {str(e)}")
            return False, {}