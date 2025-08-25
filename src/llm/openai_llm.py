import openai
from typing import Dict, Any, Tuple
import json
import logging
from .base import LLMProvider

logger = logging.getLogger(__name__)

class OpenAILLM(LLMProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        openai.api_key = api_key
        self.client = openai.OpenAI(api_key=api_key)
        self.model = "gpt-4o"
    
    def process_request(self, user_input: str, detected_language: str) -> Tuple[bool, Dict[str, Any]]:
        try:
            enhanced_input = f"[Language: {detected_language}] {user_input}"
            
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": enhanced_input}
            ]
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                functions=[self.music_function.to_dict()],
                function_call="auto",
                temperature=0.3
            )
            
            message = response.choices[0].message
            
            if message.function_call:
                try:
                    arguments = json.loads(message.function_call.arguments)
                    logger.info(f"Function call detected: {message.function_call.name} with args: {arguments}")
                    
                    if not arguments.get('language'):
                        arguments['language'] = detected_language
                    
                    return True, arguments
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse function arguments: {str(e)}")
                    return False, {}
            else:
                logger.info("No function call detected in response")
                return False, {"message": message.content}
                
        except Exception as e:
            logger.error(f"OpenAI LLM processing failed: {str(e)}")
            return False, {"error": str(e)}