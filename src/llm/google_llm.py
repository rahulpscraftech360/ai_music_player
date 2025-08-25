import google.generativeai as genai
from typing import Dict, Any, Tuple
import json
import logging
from .base import LLMProvider

logger = logging.getLogger(__name__)

class GoogleLLM(LLMProvider):
    def __init__(self, api_key: str):
        super().__init__(api_key)
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def _create_function_declaration(self):
        return genai.protos.FunctionDeclaration(
            name='play_music',
            description='Play a song from the user\'s music folder',
            parameters=genai.protos.Schema(
                type=genai.protos.Type.OBJECT,
                properties={
                    'song': genai.protos.Schema(
                        type=genai.protos.Type.STRING,
                        description='Song name or title'
                    ),
                    'artist': genai.protos.Schema(
                        type=genai.protos.Type.STRING,
                        description='Artist name (optional)'
                    ),
                    'language': genai.protos.Schema(
                        type=genai.protos.Type.STRING,
                        description='Language of the song'
                    ),
                    'romanized': genai.protos.Schema(
                        type=genai.protos.Type.STRING,
                        description='Romanized version of the song name'
                    )
                },
                required=['song', 'language']
            )
        )
    
    def process_request(self, user_input: str, detected_language: str) -> Tuple[bool, Dict[str, Any]]:
        try:
            enhanced_input = f"[Language: {detected_language}] {user_input}"
            
            tools = [
                genai.protos.Tool(
                    function_declarations=[self._create_function_declaration()]
                )
            ]
            
            chat = self.model.start_chat(
                history=[],
                enable_automatic_function_calling=False
            )
            
            response = chat.send_message(
                enhanced_input,
                tools=tools
            )
            
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'function_call'):
                        function_call = part.function_call
                        if function_call.name == 'play_music':
                            arguments = {}
                            for key, value in function_call.args.items():
                                arguments[key] = value
                            
                            if not arguments.get('language'):
                                arguments['language'] = detected_language
                            
                            logger.info(f"Gemini function call: {arguments}")
                            return True, arguments
            
            return False, {"message": response.text if hasattr(response, 'text') else "No function call"}
            
        except Exception as e:
            logger.error(f"Google LLM processing failed: {str(e)}")
            return False, {"error": str(e)}