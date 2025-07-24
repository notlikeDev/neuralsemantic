"""Structured logging for MCPLoop"""
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

class MCPLoopLogger:
    """Production-ready logger with structured output"""
    
    def __init__(self, name: str = "mcploop", log_dir: Optional[Path] = None):
        self.name = name
        self.log_dir = log_dir or Path(__file__).parent.parent.parent / "logs"
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Console handler
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)
        console.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(console)
        
        # File handler with JSON output
        log_file = self.log_dir / f"{name}_{datetime.now().strftime('%Y%m%d')}.jsonl"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(self._JsonFormatter())
        self.logger.addHandler(file_handler)
    
    class _JsonFormatter(logging.Formatter):
        """Format logs as JSON lines"""
        def format(self, record):
            log_obj = {
                'timestamp': datetime.now().isoformat(),
                'level': record.levelname,
                'module': record.module,
                'message': record.getMessage(),
                'extra': getattr(record, 'extra', {})
            }
            return json.dumps(log_obj)
    
    def info(self, msg: str, **kwargs):
        """Log info with optional extra data"""
        self.logger.info(msg, extra={'extra': kwargs})
    
    def error(self, msg: str, **kwargs):
        """Log error with optional extra data"""
        self.logger.error(msg, extra={'extra': kwargs})
    
    def debug(self, msg: str, **kwargs):
        """Log debug with optional extra data"""
        self.logger.debug(msg, extra={'extra': kwargs})
    
    def compression_result(self, original_size: int, compressed_size: int, reduction: float):
        """Log compression results"""
        self.info(
            f"✅ Compressed: {original_size} → {compressed_size} tokens ({reduction}% reduction)",
            original_size=original_size,
            compressed_size=compressed_size,
            reduction=reduction,
            type="compression_result"
        )