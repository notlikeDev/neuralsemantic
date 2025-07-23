"""Base compression module interface"""
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional
import re


class CompressionModule(ABC):
    """Abstract base class for compression modules"""
    
    def __init__(self, semantic_dict: Optional[Dict[str, str]] = None):
        self.semantic_dict = semantic_dict or {}
        self.stats = {
            'lines_processed': 0,
            'compressions_applied': 0,
            'tokens_saved': 0
        }
    
    @abstractmethod
    def can_handle(self, line: str, context: Dict) -> bool:
        """Check if this module can handle the given line"""
        pass
    
    @abstractmethod
    def compress_line(self, line: str, context: Dict) -> str:
        """Compress a single line"""
        pass
    
    @abstractmethod
    def get_priority(self) -> int:
        """Get module priority (higher = processes first)"""
        pass
    
    def update_stats(self, original: str, compressed: str):
        """Update compression statistics"""
        self.stats['lines_processed'] += 1
        if original != compressed:
            self.stats['compressions_applied'] += 1
            # Estimate token savings
            original_tokens = len(re.findall(r'\b\w+(?:_\w+)*\b', original))
            compressed_tokens = len(re.findall(r'\b\w+(?:_\w+)*\b', compressed))
            self.stats['tokens_saved'] += (original_tokens - compressed_tokens)
    
    def apply_semantic_dictionary(self, text: str) -> str:
        """Apply semantic dictionary compressions"""
        compressed = text
        
        # Sort by length to apply longer patterns first
        sorted_patterns = sorted(self.semantic_dict.items(), 
                               key=lambda x: len(x[0]), reverse=True)
        
        for original, replacement in sorted_patterns:
            if not replacement:
                continue
                
            if ' ' in original:
                # Multi-word pattern
                if original in compressed:
                    compressed = compressed.replace(original, replacement)
            else:
                # Single word with boundaries
                pattern = rf'\b{re.escape(original)}\b'
                if re.search(pattern, compressed, re.IGNORECASE):
                    # Preserve case
                    def replace_preserve_case(match):
                        matched = match.group(0)
                        if matched[0].isupper() and replacement[0].islower():
                            return replacement[0].upper() + replacement[1:]
                        elif matched[0].islower() and replacement[0].isupper():
                            return replacement[0].lower() + replacement[1:]
                        return replacement
                    
                    compressed = re.sub(pattern, replace_preserve_case, 
                                      compressed, flags=re.IGNORECASE)
        
        return compressed