"""Unified MCPLoop Compression Engine - Uses only JSON configuration"""
import re
import json
import hashlib
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime


class UnifiedCompressor:
    """Production-ready compression engine using JSON language dictionary"""
    
    def __init__(self, config_dir: Optional[Path] = None, cache_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path(__file__).parent.parent.parent / "config"
        self.cache_dir = cache_dir or Path(__file__).parent.parent.parent / "cache"
        self.cache_dir.mkdir(exist_ok=True)
        
        # Load compression patterns from JSON
        self.compression_dict = {}
        self.load_language_dictionary()
        
        # Load cache
        self._load_cache()
    
    def load_language_dictionary(self):
        """Load compression patterns from screep_language.json"""
        dict_path = self.config_dir / "screep_language.json"
        
        if not dict_path.exists():
            raise FileNotFoundError(f"Language dictionary not found at {dict_path}")
        
        with open(dict_path, 'r') as f:
            data = json.load(f)
        
        # Flatten all categories into compression dictionary
        for category, mappings in data.items():
            # Skip metadata fields
            if category in ['project_name', 'description', 'version', 'optimization_focus']:
                continue
                
            if isinstance(mappings, dict):
                for original, compressed in mappings.items():
                    if compressed:  # Skip empty replacements
                        self.compression_dict[original] = compressed
        
        print(f"Loaded {len(self.compression_dict)} compression patterns from JSON")
    
    def _load_cache(self):
        """Load compression cache"""
        self.cache = {}
        cache_file = self.cache_dir / "compression_cache.json"
        if cache_file.exists():
            try:
                self.cache = json.loads(cache_file.read_text())
            except:
                self.cache = {}
    
    def _save_cache(self):
        """Save compression cache"""
        cache_file = self.cache_dir / "compression_cache.json"
        cache_file.write_text(json.dumps(self.cache, indent=2))
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def compress(self, text: str, use_cache: bool = True) -> Dict:
        """
        Compress text using language dictionary
        Returns dict with compressed text and metrics
        """
        # Check cache
        cache_key = self._get_cache_key(text)
        if use_cache and cache_key in self.cache:
            return self.cache[cache_key]
        
        # Metrics tracking
        original_len = len(text)
        original_tokens = len(re.findall(r'\b\w+(?:_\w+)*\b', text))
        
        # Process line by line to preserve formatting
        lines = text.split('\n')
        compressed_lines = []
        
        for line in lines:
            compressed_line = self._compress_line(line)
            compressed_lines.append(compressed_line)
        
        # Join compressed lines
        compressed = '\n'.join(compressed_lines)
        
        # Calculate metrics
        compressed_len = len(compressed)
        compressed_tokens = len(re.findall(r'\b\w+(?:_\w+)*\b', compressed))
        
        result = {
            'original': text,
            'compressed': compressed,
            'metrics': {
                'original_chars': original_len,
                'compressed_chars': compressed_len,
                'char_reduction': round((1 - compressed_len/max(original_len, 1)) * 100, 1),
                'original_tokens': original_tokens,
                'compressed_tokens': compressed_tokens,
                'token_reduction': round((1 - compressed_tokens/max(original_tokens, 1)) * 100, 1),
                'compression_ratio': round(original_len/max(compressed_len, 1), 2),
                'timestamp': datetime.now().isoformat()
            }
        }
        
        # Cache result
        if use_cache:
            self.cache[cache_key] = result
            self._save_cache()
        
        return result
    
    def _compress_line(self, line: str) -> str:
        """Compress a single line"""
        if not line.strip():
            return line
        
        compressed = line
        
        # Sort patterns by length (longest first) to avoid partial matches
        sorted_patterns = sorted(self.compression_dict.items(), 
                               key=lambda x: len(x[0]), reverse=True)
        
        for original, replacement in sorted_patterns:
            if ' ' in original:
                # Multi-word pattern - exact replacement
                compressed = compressed.replace(original, replacement)
            else:
                # Single word - use word boundaries
                pattern = rf'\b{re.escape(original)}\b'
                
                # Case-preserving replacement
                def replace_preserve_case(match):
                    matched = match.group(0)
                    if matched[0].isupper() and replacement[0].islower():
                        return replacement[0].upper() + replacement[1:]
                    elif matched[0].islower() and replacement[0].isupper():
                        return replacement[0].lower() + replacement[1:]
                    return replacement
                
                compressed = re.sub(pattern, replace_preserve_case, 
                                  compressed, flags=re.IGNORECASE)
        
        # Clean up extra spaces
        compressed = re.sub(r'\s+', ' ', compressed).strip()
        
        # Preserve original indentation
        indent = len(line) - len(line.lstrip())
        if indent > 0:
            compressed = ' ' * indent + compressed.lstrip()
        
        return compressed
    
    def get_stats(self) -> Dict:
        """Get compression statistics"""
        if not self.cache:
            return {
                'cache_size': 0,
                'patterns_count': len(self.compression_dict),
                'total_compressions': 0,
                'avg_char_reduction': 0,
                'avg_token_reduction': 0
            }
        
        metrics_list = [r['metrics'] for r in self.cache.values()]
        
        return {
            'cache_size': len(self.cache),
            'patterns_count': len(self.compression_dict),
            'total_compressions': len(metrics_list),
            'avg_char_reduction': round(
                sum(m['char_reduction'] for m in metrics_list) / len(metrics_list), 1
            ),
            'avg_token_reduction': round(
                sum(m['token_reduction'] for m in metrics_list) / len(metrics_list), 1
            )
        }
    
    def reload_dictionary(self):
        """Reload compression dictionary from JSON file"""
        self.compression_dict.clear()
        self.load_language_dictionary()