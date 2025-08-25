import pygame
from pathlib import Path
from typing import Optional, Callable
import threading
import logging
import time

logger = logging.getLogger(__name__)

class AudioPlayer:
    def __init__(self):
        pygame.mixer.init()
        self.current_file = None
        self.is_playing = False
        self.is_paused = False
        self.volume = 0.7
        self.playback_thread = None
        self.on_song_end = None
        pygame.mixer.music.set_volume(self.volume)
    
    def play(self, file_path: str, on_end: Optional[Callable] = None) -> bool:
        try:
            if not Path(file_path).exists():
                logger.error(f"File not found: {file_path}")
                return False
            
            self.stop()
            
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            
            self.current_file = file_path
            self.is_playing = True
            self.is_paused = False
            self.on_song_end = on_end
            
            self.playback_thread = threading.Thread(target=self._monitor_playback)
            self.playback_thread.daemon = True
            self.playback_thread.start()
            
            logger.info(f"Playing: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to play audio: {str(e)}")
            return False
    
    def _monitor_playback(self):
        while self.is_playing and pygame.mixer.music.get_busy():
            time.sleep(0.1)
        
        if self.is_playing:
            self.is_playing = False
            if self.on_song_end:
                self.on_song_end()
    
    def pause(self) -> bool:
        if self.is_playing and not self.is_paused:
            pygame.mixer.music.pause()
            self.is_paused = True
            logger.info("Playback paused")
            return True
        return False
    
    def resume(self) -> bool:
        if self.is_paused:
            pygame.mixer.music.unpause()
            self.is_paused = False
            logger.info("Playback resumed")
            return True
        return False
    
    def stop(self) -> bool:
        if self.is_playing or self.is_paused:
            pygame.mixer.music.stop()
            self.is_playing = False
            self.is_paused = False
            self.current_file = None
            logger.info("Playback stopped")
            return True
        return False
    
    def set_volume(self, volume: float) -> bool:
        volume = max(0.0, min(1.0, volume))
        self.volume = volume
        pygame.mixer.music.set_volume(volume)
        logger.info(f"Volume set to: {volume * 100:.0f}%")
        return True
    
    def get_position(self) -> float:
        if self.is_playing:
            return pygame.mixer.music.get_pos() / 1000.0
        return 0.0
    
    def is_busy(self) -> bool:
        return pygame.mixer.music.get_busy()
    
    def get_current_info(self) -> dict:
        return {
            'current_file': self.current_file,
            'is_playing': self.is_playing,
            'is_paused': self.is_paused,
            'volume': self.volume,
            'position': self.get_position()
        }
    
    def cleanup(self):
        self.stop()
        pygame.mixer.quit()
        logger.info("Audio player cleaned up")