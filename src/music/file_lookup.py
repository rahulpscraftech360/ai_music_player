from rapidfuzz import fuzz, process
from pathlib import Path
from typing import Optional, List, Tuple, Dict, Any
import logging
from .metadata import MusicMetadata

logger = logging.getLogger(__name__)

class MusicFileLookup:
    def __init__(self, music_directory: str):
        self.music_directory = Path(music_directory)
        self.metadata = MusicMetadata(music_directory)
        self.threshold = 80
    
    def find_music_file(self, song_request: str, language: str, 
                       artist: Optional[str] = None) -> Optional[str]:
        lang_metadata = self.metadata.get_language_metadata(language)
        
        if not lang_metadata:
            logger.warning(f"No metadata found for language: {language}")
            return self._fuzzy_search_files(song_request, language)
        
        for original, data in lang_metadata.items():
            if fuzz.ratio(song_request.lower(), original.lower()) > self.threshold:
                return self._get_full_path(language, data['filename'])
        
        for original, data in lang_metadata.items():
            romanized = data.get('romanized', '')
            if fuzz.ratio(song_request.lower(), romanized.lower()) > self.threshold:
                return self._get_full_path(language, data['filename'])
            
            for alt in data.get('alternatives', []):
                if fuzz.ratio(song_request.lower(), alt.lower()) > self.threshold:
                    return self._get_full_path(language, data['filename'])
        
        best_match = self._find_best_match(song_request, lang_metadata)
        if best_match:
            return self._get_full_path(language, best_match)
        
        return self._fuzzy_search_files(song_request, language)
    
    def _find_best_match(self, query: str, metadata: Dict[str, Any]) -> Optional[str]:
        all_names = []
        filename_map = {}
        
        for original, data in metadata.items():
            all_names.append(original)
            filename_map[original] = data['filename']
            
            romanized = data.get('romanized', '')
            if romanized:
                all_names.append(romanized)
                filename_map[romanized] = data['filename']
            
            for alt in data.get('alternatives', []):
                all_names.append(alt)
                filename_map[alt] = data['filename']
        
        if not all_names:
            return None
        
        best_match = process.extractOne(query, all_names, scorer=fuzz.ratio)
        
        if best_match and best_match[1] > 60:
            matched_name = best_match[0]
            return filename_map.get(matched_name)
        
        return None
    
    def _fuzzy_search_files(self, query: str, language: str) -> Optional[str]:
        lang_dir = self.music_directory / self.metadata._normalize_language(language).capitalize()
        
        if not lang_dir.exists():
            logger.warning(f"Language directory not found: {lang_dir}")
            return None
        
        audio_files = []
        for ext in ['.mp3', '.wav', '.flac', '.m4a', '.ogg']:
            audio_files.extend(lang_dir.glob(f"*{ext}"))
        
        if not audio_files:
            return None
        
        file_names = [f.stem for f in audio_files]
        best_match = process.extractOne(query, file_names, scorer=fuzz.ratio)
        
        if best_match and best_match[1] > 60:
            for f in audio_files:
                if f.stem == best_match[0]:
                    return str(f)
        
        return None
    
    def _get_full_path(self, language: str, filename: str) -> str:
        lang_dir = self.metadata._normalize_language(language).capitalize()
        return str(self.music_directory / lang_dir / filename)
    
    def search_songs(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        all_songs = self.metadata.get_all_songs()
        results = []
        
        for song in all_songs:
            search_fields = [
                song.get('original', ''),
                song.get('romanized', '')
            ] + song.get('alternatives', [])
            
            max_score = 0
            for field in search_fields:
                if field:
                    score = fuzz.partial_ratio(query.lower(), field.lower())
                    max_score = max(max_score, score)
            
            if max_score > 50:
                results.append({
                    **song,
                    'score': max_score
                })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:limit]
    
    def get_song_info(self, filename: str) -> Optional[Dict[str, Any]]:
        for lang, metadata in self.metadata.metadata_cache.items():
            for original, data in metadata.items():
                if data.get('filename') == filename:
                    return {
                        'original': original,
                        'romanized': data.get('romanized'),
                        'filename': filename,
                        'language': lang,
                        'alternatives': data.get('alternatives', [])
                    }
        return None