from groq import Groq
from typing import Dict, Any, Tuple
import json
import logging
from .base import LLMProvider

logger = logging.getLogger(__name__)

class GroqLLM(LLMProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.client = Groq(api_key=api_key)
        self.model = "openai/gpt-oss-120b"  # Default to Mixtral, can be changed
        
    def process_request(self, user_input: str, detected_language: str) -> Tuple[bool, Dict[str, Any]]:
        try:
            enhanced_input = f"[Language: {detected_language}] {user_input}"
            
            # Create the function calling prompt
            function_prompt = f"""
{self.system_prompt}

You must respond ONLY with a JSON object for the play_music function call.
Do not include any other text or explanation.

Function schema:
{{
    "name": "play_music",
    "arguments": {{
        "song": "string - Song name or title",
        "artist": "string - Artist name (optional)",
        "language": "string - Language of the song",
        "romanized": "string - Romanized version of the song name"
    }}
}}

User request: {enhanced_input}

Response (JSON only):
"""
            
            messages = [
                {"role": "system", "content": "You are a music assistant. Respond only with valid JSON."},
                {"role": "user", "content": function_prompt}
            ]
            
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                max_tokens=500,
                top_p=0.9
            )
            
            response_text = completion.choices[0].message.content
            if response_text is None or response_text == "":
                logger.error("Groq returned empty or None content")
                logger.debug(f"Full completion object: {completion}")
                return True, {
                    "song": user_input,
                    "language": detected_language
                }
            
            response_text = response_text.strip()
            logger.info(f"Raw Groq response: {response_text}")
            
            # Try to extract JSON from the response
            try:
                # Remove any markdown code blocks if present
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                # Parse the JSON response
                response_json = json.loads(response_text)
                
                # Extract arguments
                if "arguments" in response_json:
                    arguments = response_json["arguments"]
                elif "name" in response_json and response_json["name"] == "play_music":
                    # If the response has the function structure but arguments at root level
                    arguments = {k: v for k, v in response_json.items() if k != "name"}
                else:
                    arguments = response_json
                
                # Ensure language is set and valid
                if not arguments.get('language'):
                    arguments['language'] = detected_language
                
                # Map unsupported languages to supported ones
                supported_languages = ['en', 'hi', 'kn', 'ta', 'te', 'ml']
                if arguments.get('language') not in supported_languages:
                    # Try to detect from song name
                    song_name = arguments.get('song', '').lower()
                    if 'jimmikki' in song_name or 'kammal' in song_name:
                        arguments['language'] = 'ml'  # Malayalam
                    elif any(word in song_name for word in ['tamil', 'mustafa', 'roja']):
                        arguments['language'] = 'ta'  # Tamil
                    elif any(word in song_name for word in ['telugu', 'butta', 'bomma']):
                        arguments['language'] = 'te'  # Telugu
                    elif any(word in song_name for word in ['kannada', 'singara']):
                        arguments['language'] = 'kn'  # Kannada
                    elif any(word in song_name for word in ['hindi', 'tum', 'ho']):
                        arguments['language'] = 'hi'  # Hindi
                    else:
                        arguments['language'] = 'en'  # Default to English
                
                logger.info(f"Groq function call: {arguments}")
                return True, arguments
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON from Groq response: {response_text}")
                logger.error(f"JSON decode error: {str(e)}")
                
                # Try to extract song name from plain text response
                if any(keyword in response_text.lower() for keyword in ['play', 'playing', 'song']):
                    # Basic extraction attempt
                    return True, {
                        "song": user_input,
                        "language": detected_language
                    }
                
                return False, {"message": response_text}
                
        except Exception as e:
            logger.error(f"Groq LLM processing failed: {str(e)}")
            return False, {"error": str(e)}
    
    def set_model(self, model: str):
        """
        Set the Groq model to use.
        Available models:
        - llama-3.3-70b-versatile
        - llama-3.1-70b-versatile
        - llama3-8b-8192
        - llama3-70b-8192
        - mixtral-8x7b-32768
        - gemma-7b-it
        - gemma2-9b-it
        """
        self.model = model
        logger.info(f"Groq model set to: {model}")