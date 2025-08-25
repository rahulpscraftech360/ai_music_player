import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any

from config import config
from stt import get_stt_provider
from llm import get_llm_provider
from music import MusicFileLookup
from audio import AudioPlayer, AudioRecorder
from utils.logger import setup_logging

logger = logging.getLogger(__name__)

class MusicAssistant:
    def __init__(self):
        setup_logging(config.log_level)
        
        validation = config.validate()
        if not validation['stt_configured']:
            logger.error("STT provider not configured properly")
            sys.exit(1)
        if not validation['llm_configured']:
            logger.error("LLM provider not configured properly")
            sys.exit(1)
        if not validation['music_directory_exists']:
            logger.warning(f"Music directory not found: {config.music_directory}")
            config.music_directory.mkdir(parents=True, exist_ok=True)
        
        self.stt_provider = get_stt_provider(
            config.stt_provider, 
            config.get_api_key(config.stt_provider)
        )
        self.llm_provider = get_llm_provider(
            config.llm_provider,
            config.get_api_key(config.llm_provider)
        )
        
        self.music_lookup = MusicFileLookup(str(config.music_directory))
        self.audio_player = AudioPlayer()
        self.audio_recorder = AudioRecorder()
        
        self.music_lookup.metadata.scan_and_update()
        
        logger.info("Music Assistant initialized successfully")
    
    def process_voice_command(self, audio_file: Optional[str] = None, 
                            audio_bytes: Optional[bytes] = None) -> Dict[str, Any]:
        try:
            if audio_file:
                transcript, language = self.stt_provider.transcribe(audio_file)
            elif audio_bytes:
                transcript, language = self.stt_provider.transcribe_bytes(audio_bytes)
            else:
                return {"success": False, "error": "No audio input provided"}
            
            logger.info(f"Transcript: {transcript} | Language: {language}")
            
            success, llm_response = self.llm_provider.process_request(transcript, language)
            
            if not success:
                return {
                    "success": False,
                    "transcript": transcript,
                    "language": language,
                    "response": llm_response.get("message", "Failed to process request")
                }
            
            song_name = llm_response.get('song')
            song_language = llm_response.get('language', language)
            artist = llm_response.get('artist')
            romanized = llm_response.get('romanized')
            
            logger.info(f"Looking for: {song_name} in {song_language}")
            
            music_file = self.music_lookup.find_music_file(
                romanized or song_name,
                song_language,
                artist
            )
            
            if music_file:
                play_success = self.audio_player.play(music_file)
                return {
                    "success": play_success,
                    "transcript": transcript,
                    "language": language,
                    "song": song_name,
                    "file": music_file,
                    "playing": play_success
                }
            else:
                logger.warning(f"Song not found: {song_name}")
                return {
                    "success": False,
                    "transcript": transcript,
                    "language": language,
                    "song": song_name,
                    "error": "Song not found in library"
                }
                
        except Exception as e:
            logger.error(f"Error processing voice command: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def record_and_process(self, duration: int = 5) -> Dict[str, Any]:
        import time
        
        logger.info(f"Recording for {duration} seconds...")
        self.audio_recorder.start_recording()
        
        time.sleep(duration)
        
        audio_bytes = self.audio_recorder.stop_recording()
        
        if audio_bytes:
            return self.process_voice_command(audio_bytes=audio_bytes)
        else:
            return {"success": False, "error": "Failed to record audio"}
    
    def search_music(self, query: str) -> list:
        return self.music_lookup.search_songs(query)
    
    def play_by_name(self, song_name: str, language: str = 'en') -> bool:
        music_file = self.music_lookup.find_music_file(song_name, language)
        if music_file:
            return self.audio_player.play(music_file)
        return False
    
    def get_player_status(self) -> dict:
        return self.audio_player.get_current_info()
    
    def control_playback(self, action: str) -> bool:
        actions = {
            'pause': self.audio_player.pause,
            'resume': self.audio_player.resume,
            'stop': self.audio_player.stop
        }
        
        if action in actions:
            return actions[action]()
        return False
    
    def set_volume(self, volume: float) -> bool:
        return self.audio_player.set_volume(volume)
    
    def cleanup(self):
        self.audio_player.cleanup()
        self.audio_recorder.cleanup()
        logger.info("Music Assistant cleaned up")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Multilingual AI Music Player')
    parser.add_argument('--record', type=int, help='Record audio for N seconds and process')
    parser.add_argument('--file', type=str, help='Process audio file')
    parser.add_argument('--search', type=str, help='Search for songs')
    parser.add_argument('--play', type=str, help='Play song by name')
    parser.add_argument('--language', type=str, default='en', help='Language for the song')
    parser.add_argument('--dev', action='store_true', help='Run in development mode')
    
    args = parser.parse_args()
    
    assistant = MusicAssistant()
    
    try:
        if args.record:
            result = assistant.record_and_process(args.record)
            print(f"Result: {result}")
        
        elif args.file:
            result = assistant.process_voice_command(audio_file=args.file)
            print(f"Result: {result}")
        
        elif args.search:
            results = assistant.search_music(args.search)
            for r in results:
                print(f"- {r['original']} ({r['language']}) - Score: {r['score']}")
        
        elif args.play:
            success = assistant.play_by_name(args.play, args.language)
            print(f"Playing: {success}")
            if success:
                import time
                while assistant.audio_player.is_playing:
                    time.sleep(1)
        
        else:
            print("Interactive mode. Commands:")
            print("  record <seconds> - Record and process")
            print("  play <song> <language> - Play a song")
            print("  search <query> - Search songs")
            print("  pause/resume/stop - Control playback")
            print("  volume <0-100> - Set volume")
            print("  status - Get player status")
            print("  quit - Exit")
            
            while True:
                try:
                    command = input("\n> ").strip().split()
                    if not command:
                        continue
                    
                    cmd = command[0].lower()
                    
                    if cmd == 'quit':
                        break
                    elif cmd == 'record' and len(command) > 1:
                        result = assistant.record_and_process(int(command[1]))
                        print(f"Result: {result}")
                    elif cmd == 'play' and len(command) > 1:
                        lang = command[2] if len(command) > 2 else 'en'
                        success = assistant.play_by_name(command[1], lang)
                        print(f"Playing: {success}")
                    elif cmd == 'search' and len(command) > 1:
                        results = assistant.search_music(' '.join(command[1:]))
                        for r in results[:5]:
                            print(f"- {r['original']} ({r['language']})")
                    elif cmd in ['pause', 'resume', 'stop']:
                        success = assistant.control_playback(cmd)
                        print(f"{cmd}: {success}")
                    elif cmd == 'volume' and len(command) > 1:
                        success = assistant.set_volume(float(command[1]) / 100)
                        print(f"Volume set: {success}")
                    elif cmd == 'status':
                        print(assistant.get_player_status())
                    else:
                        print("Unknown command")
                        
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"Error: {e}")
    
    finally:
        assistant.cleanup()

if __name__ == "__main__":
    main()