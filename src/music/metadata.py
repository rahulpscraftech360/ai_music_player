import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

class MusicMetadata:
    def __init__(self, music_directory: str):
        self.music_directory = Path(music_directory)
        self.metadata_file = "metadata.json"
        self.metadata_cache = {}
        self.load_all_metadata()
    
    def load_all_metadata(self):
        try:
            for lang_dir in self.music_directory.iterdir():
                if lang_dir.is_dir():
                    metadata_path = lang_dir / self.metadata_file
                    if metadata_path.exists():
                        with open(metadata_path, 'r', encoding='utf-8') as f:
                            self.metadata_cache[lang_dir.name.lower()] = json.load(f)
                        logger.info(f"Loaded metadata for {lang_dir.name}")
        except Exception as e:
            logger.error(f"Failed to load metadata: {str(e)}")
    
    def get_language_metadata(self, language: str) -> Dict[str, Any]:
        lang_key = self._normalize_language(language)
        return self.metadata_cache.get(lang_key, {})
    
    def _normalize_language(self, language: str) -> str:
        language_map = {
            'en': 'english',
            'english': 'english',
            'hi': 'hindi',
            'hindi': 'hindi',
            'kn': 'kannada',
            'kannada': 'kannada',
            'ta': 'tamil',
            'tamil': 'tamil',
            'te': 'telugu',
            'telugu': 'telugu',
            'ml': 'malayalam',
            'malayalam': 'malayalam'
        }
        return language_map.get(language.lower(), language.lower())
    
    def add_song(self, language: str, original_name: str, romanized: str, 
                 filename: str, alternatives: List[str] = None):
        lang_key = self._normalize_language(language)
        lang_dir = self.music_directory / lang_key.capitalize()
        
        if not lang_dir.exists():
            lang_dir.mkdir(parents=True, exist_ok=True)
        
        if lang_key not in self.metadata_cache:
            self.metadata_cache[lang_key] = {}
        
        self.metadata_cache[lang_key][original_name] = {
            "romanized": romanized,
            "filename": filename,
            "alternatives": alternatives or []
        }
        
        self.save_metadata(lang_key)
    
    def save_metadata(self, language: str):
        lang_key = self._normalize_language(language)
        lang_dir = self.music_directory / lang_key.capitalize()
        metadata_path = lang_dir / self.metadata_file
        
        try:
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(self.metadata_cache.get(lang_key, {}), f, 
                         ensure_ascii=False, indent=2)
            logger.info(f"Saved metadata for {lang_key}")
        except Exception as e:
            logger.error(f"Failed to save metadata: {str(e)}")
    
    def get_all_songs(self, language: Optional[str] = None) -> List[Dict[str, Any]]:
        songs = []
        
        if language:
            lang_metadata = self.get_language_metadata(language)
            for original, data in lang_metadata.items():
                songs.append({
                    "original": original,
                    "romanized": data.get("romanized"),
                    "filename": data.get("filename"),
                    "language": self._normalize_language(language),
                    "alternatives": data.get("alternatives", [])
                })
        else:
            for lang, metadata in self.metadata_cache.items():
                for original, data in metadata.items():
                    songs.append({
                        "original": original,
                        "romanized": data.get("romanized"),
                        "filename": data.get("filename"),
                        "language": lang,
                        "alternatives": data.get("alternatives", [])
                    })
        
        return songs
    
    def scan_and_update(self):
        for lang_dir in self.music_directory.iterdir():
            if lang_dir.is_dir():
                lang_key = lang_dir.name.lower()
                
                for file_path in lang_dir.glob("*"):
                    if file_path.suffix.lower() in ['.mp3', '.wav', '.flac', '.m4a', '.ogg']:
                        filename = file_path.name
                        base_name = file_path.stem
                        
                        romanized = base_name.replace('_', ' ')
                        
                        existing = False
                        if lang_key in self.metadata_cache:
                            for _, data in self.metadata_cache[lang_key].items():
                                if data.get("filename") == filename:
                                    existing = True
                                    break
                        
                        if not existing:
                            self.add_song(lang_key, romanized, romanized, 
                                        filename, [base_name])
                            logger.info(f"Added new song: {filename} in {lang_key}")