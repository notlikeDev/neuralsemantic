"""Metrics and results for compression"""
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
import time


@dataclass
class CompressionResult:
    """Result of compression with metrics"""
    original_text: str
    compressed_text: str
    original_tokens: int
    compressed_tokens: int
    token_reduction: float
    pattern_matches: int
    quality_score: float
    compression_time: float
    warnings: List[str]
    metadata: Optional[Dict[str, Any]] = None


class CompressionMetrics:
    """Calculate compression metrics"""
    
    def __init__(self):
        self.start_time = None
        
    def start_timing(self):
        """Start timing compression"""
        self.start_time = time.time()
        
    def create_result(self, original: str, compressed: str, 
                     pattern_matches: int) -> CompressionResult:
        """Create compression result with metrics"""
        # Simple token counting (words)
        original_tokens = len(original.split())
        compressed_tokens = len(compressed.split())
        
        # Calculate reduction
        if original_tokens > 0:
            token_reduction = 1 - (compressed_tokens / original_tokens)
        else:
            token_reduction = 0
            
        # Calculate quality score (simple heuristic)
        quality = 1.0
        compression_ratio = len(compressed) / len(original) if len(original) > 0 else 1
        
        # Penalize too much compression
        if compression_ratio < 0.3:
            quality *= 0.8
        elif compression_ratio < 0.2:
            quality *= 0.6
            
        # Bonus for good compression
        if 0.4 <= compression_ratio <= 0.6:
            quality *= 1.1
            
        quality = min(1.0, quality)
        
        # Timing
        compression_time = time.time() - self.start_time if self.start_time else 0
        
        # Warnings
        warnings = []
        if compression_ratio < 0.3:
            warnings.append("Very high compression - some context may be lost")
            
        return CompressionResult(
            original_text=original,
            compressed_text=compressed,
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            token_reduction=token_reduction,
            pattern_matches=pattern_matches,
            quality_score=quality,
            compression_time=compression_time,
            warnings=warnings
        )