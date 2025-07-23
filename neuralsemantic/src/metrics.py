"""Compression metrics and quality assessment"""
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import time


@dataclass
class CompressionResult:
    """Result of a compression operation"""
    original_text: str
    compressed_text: str
    original_chars: int
    compressed_chars: int
    original_tokens: int
    compressed_tokens: int
    char_reduction: float
    token_reduction: float
    compression_time_ms: float
    quality_score: float
    warnings: List[str]
    pattern_matches: int
    
    @property
    def is_successful(self) -> bool:
        """Check if compression was successful"""
        return self.token_reduction > 0 and self.quality_score >= 0.7


class CompressionMetrics:
    """Track and analyze compression performance"""
    
    def __init__(self):
        self.history: List[CompressionResult] = []
        self._start_time: Optional[float] = None
    
    def start_timing(self):
        """Start timing a compression operation"""
        self._start_time = time.time()
    
    def end_timing(self) -> float:
        """End timing and return milliseconds elapsed"""
        if self._start_time is None:
            return 0.0
        elapsed = (time.time() - self._start_time) * 1000
        self._start_time = None
        return elapsed
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text"""
        # Simple estimation: ~4 chars per token
        # More accurate would use tiktoken or similar
        words = text.split()
        token_estimate = 0
        
        for word in words:
            # Rough heuristic
            if len(word) <= 4:
                token_estimate += 1
            elif len(word) <= 8:
                token_estimate += 2
            else:
                token_estimate += len(word) // 4
                
        return max(1, token_estimate)
    
    def calculate_quality_score(self, original: str, compressed: str, 
                               pattern_matches: int) -> Tuple[float, List[str]]:
        """Calculate compression quality score and warnings"""
        warnings = []
        score = 1.0
        
        # Check for over-compression
        reduction = 1 - (len(compressed) / len(original))
        if reduction > 0.7:
            warnings.append("Very high compression (>70%) may affect readability")
            score *= 0.8
        
        # Check for low pattern matches
        expected_matches = len(original.split()) // 5  # Rough estimate
        if pattern_matches < expected_matches * 0.5:
            warnings.append(f"Low pattern match rate ({pattern_matches} matches)")
            score *= 0.9
        
        # Check for consistency (simple heuristic)
        if "impl" in compressed and "implementation" in compressed:
            warnings.append("Inconsistent compression detected")
            score *= 0.85
        
        # Bonus for good compression ratio
        if 0.25 <= reduction <= 0.5:
            score *= 1.1
        
        return min(1.0, max(0.0, score)), warnings
    
    def create_result(self, original: str, compressed: str, 
                     pattern_matches: int) -> CompressionResult:
        """Create a compression result with metrics"""
        compression_time = self.end_timing()
        
        original_chars = len(original)
        compressed_chars = len(compressed)
        original_tokens = self.estimate_tokens(original)
        compressed_tokens = self.estimate_tokens(compressed)
        
        char_reduction = 1 - (compressed_chars / original_chars) if original_chars > 0 else 0
        token_reduction = 1 - (compressed_tokens / original_tokens) if original_tokens > 0 else 0
        
        quality_score, warnings = self.calculate_quality_score(
            original, compressed, pattern_matches
        )
        
        result = CompressionResult(
            original_text=original,
            compressed_text=compressed,
            original_chars=original_chars,
            compressed_chars=compressed_chars,
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            char_reduction=char_reduction,
            token_reduction=token_reduction,
            compression_time_ms=compression_time,
            quality_score=quality_score,
            warnings=warnings,
            pattern_matches=pattern_matches
        )
        
        self.history.append(result)
        return result
    
    def get_average_metrics(self) -> Dict[str, float]:
        """Get average metrics from history"""
        if not self.history:
            return {
                'avg_char_reduction': 0.0,
                'avg_token_reduction': 0.0,
                'avg_quality_score': 0.0,
                'avg_time_ms': 0.0,
                'total_compressions': 0
            }
        
        return {
            'avg_char_reduction': sum(r.char_reduction for r in self.history) / len(self.history),
            'avg_token_reduction': sum(r.token_reduction for r in self.history) / len(self.history),
            'avg_quality_score': sum(r.quality_score for r in self.history) / len(self.history),
            'avg_time_ms': sum(r.compression_time_ms for r in self.history) / len(self.history),
            'total_compressions': len(self.history)
        }
    
    def get_summary_report(self) -> str:
        """Generate a summary report of compression performance"""
        metrics = self.get_average_metrics()
        
        if metrics['total_compressions'] == 0:
            return "No compressions performed yet."
        
        report = f"""Neural Semantic Compression Report
==================================
Total Compressions: {metrics['total_compressions']}
Average Character Reduction: {metrics['avg_char_reduction']:.1%}
Average Token Reduction: {metrics['avg_token_reduction']:.1%}
Average Quality Score: {metrics['avg_quality_score']:.2f}/1.0
Average Processing Time: {metrics['avg_time_ms']:.1f}ms

Recent Performance:
"""
        
        # Add last 5 compressions
        for result in self.history[-5:]:
            report += f"\n- {result.token_reduction:.1%} reduction, "
            report += f"quality: {result.quality_score:.2f}, "
            report += f"time: {result.compression_time_ms:.1f}ms"
            if result.warnings:
                report += f" ({', '.join(result.warnings)})"
        
        return report