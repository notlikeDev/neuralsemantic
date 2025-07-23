"""Neural Semantic Compression Engine - Core compression logic"""
from typing import Dict, Optional, List, Tuple
from pathlib import Path
import re
import json
import hashlib
from datetime import datetime

from .patterns import PatternManager, CompressionPattern, PatternType
from .metrics import CompressionMetrics, CompressionResult


class CompressionContext:
    """Track context during compression"""
    def __init__(self):
        self.in_code_block = False
        self.in_header = False
        self.current_line = 0
        self.compression_level = "normal"
    
    def update(self, line: str, line_num: int):
        """Update context based on current line"""
        self.current_line = line_num
        
        # Check for code blocks
        if line.strip().startswith("```"):
            self.in_code_block = not self.in_code_block
        
        # Check for headers
        self.in_header = line.strip().startswith("#") and not self.in_code_block
        
        # Determine compression level
        if self.in_code_block:
            self.compression_level = "none"
        elif self.in_header:
            self.compression_level = "light"
        elif line.strip().startswith("-") or line.strip().startswith("*"):
            self.compression_level = "aggressive"
        else:
            self.compression_level = "normal"


class NeuralSemanticEngine:
    """Main compression engine for Neural Semantic Compiler"""
    
    def __init__(self, 
                 patterns_dir: Optional[Path] = None,
                 cache_dir: Optional[Path] = None,
                 enable_cache: bool = True):
        self.pattern_manager = PatternManager(patterns_dir)
        self.metrics = CompressionMetrics()
        self.cache_dir = cache_dir or Path.home() / ".neuralsemantic" / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.enable_cache = enable_cache
        self._cache = {}
        self._load_cache()
    
    def _load_cache(self):
        """Load compression cache"""
        cache_file = self.cache_dir / "compression_cache.json"
        if cache_file.exists() and self.enable_cache:
            try:
                with open(cache_file, 'r') as f:
                    self._cache = json.load(f)
            except:
                self._cache = {}
    
    def _save_cache(self):
        """Save compression cache"""
        if not self.enable_cache:
            return
            
        cache_file = self.cache_dir / "compression_cache.json"
        try:
            # Keep only recent entries (last 1000)
            if len(self._cache) > 1000:
                recent = sorted(self._cache.items(), 
                              key=lambda x: x[1].get('timestamp', 0))[-1000:]
                self._cache = dict(recent)
            
            with open(cache_file, 'w') as f:
                json.dump(self._cache, f)
        except:
            pass
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def compress(self, text: str, options: Optional[Dict] = None) -> CompressionResult:
        """Compress text using Neural Semantic patterns"""
        options = options or {}
        
        # Check cache
        if self.enable_cache and options.get('use_cache', True):
            cache_key = self._get_cache_key(text)
            if cache_key in self._cache:
                cached = self._cache[cache_key]
                return CompressionResult(
                    original_text=text,
                    compressed_text=cached['compressed'],
                    original_chars=len(text),
                    compressed_chars=len(cached['compressed']),
                    original_tokens=cached.get('original_tokens', 0),
                    compressed_tokens=cached.get('compressed_tokens', 0),
                    char_reduction=cached.get('char_reduction', 0),
                    token_reduction=cached.get('token_reduction', 0),
                    compression_time_ms=0,
                    quality_score=cached.get('quality_score', 1.0),
                    warnings=[],
                    pattern_matches=cached.get('pattern_matches', 0)
                )
        
        # Start timing
        self.metrics.start_timing()
        
        # Process text
        compressed_lines = []
        pattern_matches = 0
        context = CompressionContext()
        
        for line_num, line in enumerate(text.split('\n')):
            context.update(line, line_num)
            
            if context.compression_level == "none":
                compressed_lines.append(line)
            else:
                compressed_line, matches = self._compress_line(line, context)
                compressed_lines.append(compressed_line)
                pattern_matches += matches
        
        compressed_text = '\n'.join(compressed_lines)
        
        # Create result
        result = self.metrics.create_result(text, compressed_text, pattern_matches)
        
        # Cache result
        if self.enable_cache and result.is_successful:
            cache_key = self._get_cache_key(text)
            self._cache[cache_key] = {
                'compressed': compressed_text,
                'original_tokens': result.original_tokens,
                'compressed_tokens': result.compressed_tokens,
                'char_reduction': result.char_reduction,
                'token_reduction': result.token_reduction,
                'quality_score': result.quality_score,
                'pattern_matches': result.pattern_matches,
                'timestamp': datetime.now().isoformat()
            }
            self._save_cache()
        
        return result
    
    def _compress_line(self, line: str, context: CompressionContext) -> Tuple[str, int]:
        """Compress a single line based on context"""
        if not line.strip():
            return line, 0
        
        # Apply patterns by priority
        working_text = line
        pattern_matches = 0
        replacements = []
        
        # Get patterns appropriate for context
        patterns = self._get_context_patterns(context)
        
        # Phase 1: Mark patterns for replacement
        position = 0
        while position < len(working_text):
            match_info = self.pattern_manager.find_pattern(working_text.lower(), position)
            
            if match_info:
                pattern, length = match_info
                if self._should_apply_pattern(pattern, context):
                    # Store replacement info
                    actual_text = working_text[position:position + length]
                    replacements.append((position, length, actual_text, pattern))
                    position += length
                    pattern_matches += 1
                else:
                    position += 1
            else:
                position += 1
        
        # Phase 2: Apply replacements in reverse order
        for pos, length, original, pattern in reversed(replacements):
            # Preserve case if needed
            if pattern.case_sensitive:
                replacement = pattern.compressed
            else:
                replacement = self._preserve_case(original, pattern.compressed)
            
            working_text = working_text[:pos] + replacement + working_text[pos + length:]
        
        return working_text, pattern_matches
    
    def _get_context_patterns(self, context: CompressionContext) -> List[CompressionPattern]:
        """Get patterns appropriate for current context"""
        all_patterns = self.pattern_manager.get_patterns_by_priority()
        
        if context.compression_level == "light":
            # Only high-priority patterns for headers
            return [p for p in all_patterns if p.priority >= 700]
        elif context.compression_level == "aggressive":
            # All patterns for lists
            return all_patterns
        else:
            # Normal: exclude very low priority
            return [p for p in all_patterns if p.priority >= 300]
    
    def _should_apply_pattern(self, pattern: CompressionPattern, 
                            context: CompressionContext) -> bool:
        """Check if pattern should be applied in current context"""
        # Skip abbreviations in headers
        if context.in_header and pattern.pattern_type == PatternType.ABBREVIATION:
            return False
        
        # Apply all patterns in aggressive mode
        if context.compression_level == "aggressive":
            return True
        
        # Normal filtering
        return pattern.priority >= 400 or context.compression_level == "normal"
    
    def _preserve_case(self, original: str, replacement: str) -> str:
        """Preserve case when replacing text"""
        if original.isupper():
            return replacement.upper()
        elif original[0].isupper():
            return replacement[0].upper() + replacement[1:]
        return replacement
    
    def decompress(self, compressed_text: str) -> str:
        """Attempt to decompress text (limited reversibility)"""
        # Build reverse mapping
        reverse_map = {}
        for pattern in self.pattern_manager.get_patterns_by_priority():
            # Only safe reversals
            if pattern.compressed not in reverse_map:
                reverse_map[pattern.compressed] = pattern.original
        
        # Apply reversals
        decompressed = compressed_text
        for compressed, original in sorted(reverse_map.items(), 
                                         key=lambda x: len(x[0]), reverse=True):
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(compressed) + r'\b'
            decompressed = re.sub(pattern, original, decompressed, flags=re.IGNORECASE)
        
        return decompressed
    
    def analyze_text(self, text: str) -> Dict:
        """Analyze text for compression opportunities"""
        analysis = {
            'total_chars': len(text),
            'total_words': len(text.split()),
            'estimated_tokens': self.metrics.estimate_tokens(text),
            'potential_patterns': [],
            'recommendations': []
        }
        
        # Find frequent long words
        word_freq = {}
        for word in re.findall(r'\b\w+\b', text.lower()):
            if len(word) > 8:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Suggest new patterns
        for word, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]:
            if freq > 2:
                analysis['potential_patterns'].append({
                    'word': word,
                    'frequency': freq,
                    'potential_savings': (len(word) - 4) * freq
                })
        
        # Compression preview
        result = self.compress(text)
        analysis['preview'] = {
            'token_reduction': f"{result.token_reduction:.1%}",
            'quality_score': result.quality_score,
            'warnings': result.warnings
        }
        
        return analysis