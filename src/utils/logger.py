import logging
import sys
import io
from pathlib import Path
from datetime import datetime

def setup_logging(level: str = "INFO"):
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / f"music_app_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create handlers with UTF-8 encoding
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    
    # Create a stream handler with UTF-8 encoding
    # Wrap stdout with TextIOWrapper to handle UTF-8
    stream_handler = logging.StreamHandler()
    if hasattr(stream_handler.stream, 'reconfigure'):
        try:
            stream_handler.stream.reconfigure(encoding='utf-8')
        except:
            # If reconfigure fails, replace the stream
            stream_handler.setStream(io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8'))
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[file_handler, stream_handler]
    )
    
    logging.getLogger("pygame").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized - Level: {level}, File: {log_file}")