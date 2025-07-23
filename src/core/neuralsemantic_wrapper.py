"""Neural Semantic Wrapper - Bridge between old MCPLoop code and new neuralsemantic modules"""
import sys
from pathlib import Path
from typing import Dict, Optional

# Add neuralsemantic to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from neuralsemantic.src.engine import NeuralSemanticEngine


class NeuralSemanticWrapper:
    """Wrapper to maintain compatibility with existing MCPLoop code"""
    
    def __init__(self):
        self.engine = NeuralSemanticEngine()
        
        # Compatibility attributes
        self.compression_dict = {}
        self._load_patterns()
    
    def _load_patterns(self):
        """Load patterns for compatibility"""
        # Convert patterns to dictionary format for backward compatibility
        patterns = self.engine.pattern_manager.get_patterns_by_priority()
        
        for pattern in patterns:
            self.compression_dict[pattern.original] = pattern.compressed
    
    def reload_dictionary(self):
        """Reload compression patterns"""
        self._load_patterns()
    
    def compress(self, text: str, use_cache: bool = True) -> Dict:
        """
        Compress text using Neural Semantic Engine
        
        Returns dict for compatibility with old interface
        """
        options = {'use_cache': use_cache}
        result = self.engine.compress(text, options)
        
        # Convert to old format
        return {
            'compressed': result.compressed_text,
            'metrics': {
                'original_chars': result.original_chars,
                'compressed_chars': result.compressed_chars,
                'original_tokens': result.original_tokens,
                'compressed_tokens': result.compressed_tokens,
                'char_reduction': result.char_reduction,
                'token_reduction': result.token_reduction,
                'compression_ratio': result.token_reduction,  # Compatibility
                'time_ms': result.compression_time_ms,
                'quality_score': result.quality_score,
                'pattern_matches': result.pattern_matches
            },
            'warnings': result.warnings,
            'success': result.is_successful
        }
    
    def decompress(self, compressed_text: str) -> str:
        """Decompress text (limited reversibility)"""
        return self.engine.decompress(compressed_text)
    
    def analyze(self, text: str) -> Dict:
        """Analyze text for compression opportunities"""
        return self.engine.analyze_text(text)
    
    def get_stats(self) -> Dict:
        """Get compression statistics"""
        metrics = self.engine.metrics.get_average_metrics()
        
        return {
            'total_compressions': metrics['total_compressions'],
            'average_reduction': metrics['avg_token_reduction'],
            'average_quality': metrics['avg_quality_score'],
            'patterns_loaded': len(self.compression_dict)
        }


# Alias for backward compatibility
NSCWrapper = NeuralSemanticWrapper