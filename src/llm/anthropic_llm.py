import anthropic
from typing import Dict, Any, Tuple
import json
import logging
from .base import LLMProvider

logger = logging.getLogger(__name__)

class AnthropicLLM(LLMProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20241022"
    
    def process_request(self, user_input: str, detected_language: str) -> Tuple[bool, Dict[str, Any]]:
        try:
            enhanced_input = f"[Language: {detected_language}] {user_input}"
            
            tools = [
                {
                    "name": "play_music",
                    "description": "Play a song from the user's music folder",
                    "input_schema": {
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
                }
            ]
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                temperature=0.3,
                system=self.system_prompt,
                messages=[
                    {"role": "user", "content": enhanced_input}
                ],
                tools=tools
            )
            
            if message.content:
                for content in message.content:
                    if content.type == "tool_use" and content.name == "play_music":
                        arguments = content.input
                        
                        if not arguments.get('language'):
                            arguments['language'] = detected_language
                        
                        logger.info(f"Claude function call: {arguments}")
                        return True, arguments
                    elif content.type == "text":
                        logger.info(f"Claude text response: {content.text}")
            
            return False, {"message": "No function call detected"}
            
        except Exception as e:
            logger.error(f"Anthropic LLM processing failed: {str(e)}")
            return False, {"error": str(e)}