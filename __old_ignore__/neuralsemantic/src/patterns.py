"""Pattern management for Neural Semantic compression"""
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import json
import re
from dataclasses import dataclass, field
from enum import Enum


class PatternType(Enum):
    """Types of compression patterns"""
    PHRASE = "phrase"          # Multi-word phrases
    COMPOUND = "compound"      # Compound words
    WORD = "word"             # Single words
    ABBREVIATION = "abbrev"   # Common abbreviations


@dataclass
class CompressionPattern:
    """A single compression pattern"""
    original: str
    compressed: str
    pattern_type: PatternType
    priority: int = 500
    savings: int = field(init=False)
    case_sensitive: bool = False
    
    def __post_init__(self):
        self.savings = len(self.original) - len(self.compressed)


class PatternManager:
    """Manages compression patterns with conflict resolution"""
    
    def __init__(self, patterns_dir: Optional[Path] = None):
        self.patterns_dir = patterns_dir or Path(__file__).parent.parent / "patterns"
        self.patterns: Dict[PatternType, List[CompressionPattern]] = {
            pattern_type: [] for pattern_type in PatternType
        }
        self._pattern_trie = {}
        self._load_default_patterns()
    
    def _load_default_patterns(self):
        """Load default compression patterns"""
        # Core technical patterns
        technical_patterns = [
            # Technical core terms
            ("authentication", "auth", PatternType.WORD, 900),
            ("authorization", "authz", PatternType.WORD, 900),
            ("configuration", "cfg", PatternType.WORD, 900),
            ("implementation", "impl", PatternType.WORD, 900),
            ("management", "mgmt", PatternType.WORD, 900),
            ("parameters", "params", PatternType.WORD, 850),
            ("processing", "proc", PatternType.WORD, 850),
            ("development", "dev", PatternType.WORD, 850),
            ("production", "prod", PatternType.WORD, 850),
            ("environment", "env", PatternType.WORD, 850),
            
            # Compound patterns
            ("desktop application", "dsktp-app", PatternType.COMPOUND, 800),
            ("session management", "sess-mgmt", PatternType.COMPOUND, 800),
            ("error handling", "err-hndl", PatternType.COMPOUND, 800),
            ("data processing", "data-proc", PatternType.COMPOUND, 800),
            
            # Common abbreviations
            ("with", "w/", PatternType.ABBREVIATION, 400),
            ("without", "w/o", PatternType.ABBREVIATION, 400),
            ("for", "4", PatternType.ABBREVIATION, 300),
            ("to", "2", PatternType.ABBREVIATION, 300),
        ]
        
        for original, compressed, pattern_type, priority in technical_patterns:
            pattern = CompressionPattern(original, compressed, pattern_type, priority)
            self.add_pattern(pattern)
    
    def load_from_file(self, file_path: Path) -> int:
        """Load patterns from JSON file"""
        if not file_path.exists():
            return 0
            
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        count = 0
        for pattern_data in data.get('patterns', []):
            try:
                pattern = CompressionPattern(
                    original=pattern_data['original'],
                    compressed=pattern_data['compressed'],
                    pattern_type=PatternType(pattern_data.get('type', 'word')),
                    priority=pattern_data.get('priority', 500),
                    case_sensitive=pattern_data.get('case_sensitive', False)
                )
                self.add_pattern(pattern)
                count += 1
            except (KeyError, ValueError):
                continue
                
        return count
    
    def add_pattern(self, pattern: CompressionPattern) -> bool:
        """Add a pattern with conflict checking"""
        # Check for conflicts
        if self._would_create_conflict(pattern):
            return False
            
        self.patterns[pattern.pattern_type].append(pattern)
        self._update_trie(pattern)
        return True
    
    def _would_create_conflict(self, new_pattern: CompressionPattern) -> bool:
        """Check if pattern would create conflicts"""
        # Check if compressed form matches any existing original
        for patterns in self.patterns.values():
            for existing in patterns:
                if new_pattern.compressed == existing.original:
                    return True
                if existing.compressed == new_pattern.original:
                    return True
        return False
    
    def _update_trie(self, pattern: CompressionPattern):
        """Update pattern trie for efficient matching"""
        # Simple trie implementation for pattern matching
        node = self._pattern_trie
        for char in pattern.original:
            if char not in node:
                node[char] = {}
            node = node[char]
        node['_pattern'] = pattern
    
    def get_patterns_by_priority(self) -> List[CompressionPattern]:
        """Get all patterns sorted by priority"""
        all_patterns = []
        for patterns in self.patterns.values():
            all_patterns.extend(patterns)
        return sorted(all_patterns, key=lambda p: p.priority, reverse=True)
    
    def find_pattern(self, text: str, position: int) -> Optional[Tuple[CompressionPattern, int]]:
        """Find longest matching pattern at position"""
        node = self._pattern_trie
        best_pattern = None
        best_length = 0
        
        for i in range(position, min(position + 50, len(text))):
            char = text[i]
            if char not in node:
                break
            node = node[char]
            if '_pattern' in node:
                best_pattern = node['_pattern']
                best_length = i - position + 1
                
        return (best_pattern, best_length) if best_pattern else None
    
    def export_patterns(self, file_path: Path):
        """Export patterns to JSON file"""
        patterns_data = {
            'version': '1.0',
            'patterns': []
        }
        
        for pattern in self.get_patterns_by_priority():
            patterns_data['patterns'].append({
                'original': pattern.original,
                'compressed': pattern.compressed,
                'type': pattern.pattern_type.value,
                'priority': pattern.priority,
                'case_sensitive': pattern.case_sensitive,
                'savings': pattern.savings
            })
        
        with open(file_path, 'w') as f:
            json.dump(patterns_data, f, indent=2)