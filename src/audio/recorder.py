import pyaudio
import wave
import threading
import numpy as np
from typing import Optional, Callable
import logging
import io

logger = logging.getLogger(__name__)

class AudioRecorder:
    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = 1024
        self.format = pyaudio.paInt16
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.frames = []
        self.is_recording = False
        self.recording_thread = None
    
    def start_recording(self) -> bool:
        if self.is_recording:
            logger.warning("Already recording")
            return False
        
        try:
            self.frames = []
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            self.is_recording = True
            self.recording_thread = threading.Thread(target=self._record)
            self.recording_thread.start()
            
            logger.info("Recording started")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start recording: {str(e)}")
            return False
    
    def _record(self):
        while self.is_recording:
            try:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                self.frames.append(data)
            except Exception as e:
                logger.error(f"Recording error: {str(e)}")
                break
    
    def stop_recording(self) -> Optional[bytes]:
        if not self.is_recording:
            logger.warning("Not currently recording")
            return None
        
        self.is_recording = False
        
        if self.recording_thread:
            self.recording_thread.join()
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        
        logger.info("Recording stopped")
        
        return self._get_wav_bytes()
    
    def _get_wav_bytes(self) -> bytes:
        wav_buffer = io.BytesIO()
        
        with wave.open(wav_buffer, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.format))
            wf.setframerate(self.sample_rate)
            wf.writeframes(b''.join(self.frames))
        
        wav_buffer.seek(0)
        return wav_buffer.read()
    
    def save_recording(self, filename: str) -> bool:
        if not self.frames:
            logger.warning("No recording to save")
            return False
        
        try:
            with wave.open(filename, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(self.frames))
            
            logger.info(f"Recording saved to: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save recording: {str(e)}")
            return False
    
    def get_audio_level(self) -> float:
        if not self.is_recording or not self.frames:
            return 0.0
        
        try:
            last_frame = self.frames[-1] if self.frames else b''
            audio_data = np.frombuffer(last_frame, dtype=np.int16)
            if len(audio_data) > 0:
                level = np.abs(audio_data).mean() / 32768.0
                return min(1.0, level)
        except:
            pass
        
        return 0.0
    
    def cleanup(self):
        if self.is_recording:
            self.stop_recording()
        
        self.audio.terminate()
        logger.info("Audio recorder cleaned up")