# Neural Semantic API Documentation

## Overview

Neural Semantic is a compression engine designed specifically for optimizing Large Language Model (LLM) interactions by reducing token usage while preserving semantic meaning.

## Core Classes

### NeuralSemanticEngine

The main compression engine that orchestrates pattern matching, context analysis, and compression operations.

```python
from neuralsemantic import NeuralSemanticEngine

engine = NeuralSemanticEngine(
    patterns_dir=None,  # Optional: custom patterns directory
    cache_dir=None,     # Optional: custom cache directory  
    enable_cache=True   # Enable/disable caching
)
```

#### Methods

##### compress(text: str, options: Optional[Dict] = None) -> CompressionResult

Compress text using Neural Semantic patterns.

```python
result = engine.compress(text, options={
    'use_cache': True  # Use cached results if available
})

print(f"Token reduction: {result.token_reduction:.1%}")
print(f"Quality score: {result.quality_score:.2f}")
```

##### decompress(compressed_text: str) -> str

Attempt to decompress text (limited reversibility).

```python
original = engine.decompress(compressed_text)
```

##### analyze_text(text: str) -> Dict

Analyze text for compression opportunities.

```python
analysis = engine.analyze_text(text)
print(f"Potential patterns: {len(analysis['potential_patterns'])}")
```

### PatternManager

Manages compression patterns with conflict resolution.

```python
from neuralsemantic import PatternManager

manager = PatternManager()
```

#### Methods

##### add_pattern(pattern: CompressionPattern) -> bool

Add a new compression pattern with conflict checking.

```python
from neuralsemantic.src.patterns import CompressionPattern, PatternType

pattern = CompressionPattern(
    original="machine learning",
    compressed="ml",
    pattern_type=PatternType.COMPOUND,
    priority=800
)

success = manager.add_pattern(pattern)
```

##### load_from_file(file_path: Path) -> int

Load patterns from a JSON file.

```python
count = manager.load_from_file(Path("custom_patterns.json"))
print(f"Loaded {count} patterns")
```

##### get_patterns_by_priority() -> List[CompressionPattern]

Get all patterns sorted by priority.

```python
patterns = manager.get_patterns_by_priority()
for p in patterns[:10]:
    print(f"{p.original} → {p.compressed} (priority: {p.priority})")
```

### CompressionMetrics

Track and analyze compression performance.

```python
from neuralsemantic import CompressionMetrics

metrics = CompressionMetrics()
```

#### Methods

##### create_result(...) -> CompressionResult

Create a compression result with metrics.

##### get_average_metrics() -> Dict[str, float]

Get average performance metrics.

```python
avg = metrics.get_average_metrics()
print(f"Average token reduction: {avg['avg_token_reduction']:.1%}")
```

##### get_summary_report() -> str

Generate a human-readable performance report.

```python
report = metrics.get_summary_report()
print(report)
```

## Data Classes

### CompressionResult

Result of a compression operation.

```python
@dataclass
class CompressionResult:
    original_text: str
    compressed_text: str
    original_chars: int
    compressed_chars: int
    original_tokens: int
    compressed_tokens: int
    char_reduction: float      # 0.0-1.0
    token_reduction: float     # 0.0-1.0
    compression_time_ms: float
    quality_score: float       # 0.0-1.0
    warnings: List[str]
    pattern_matches: int
    
    @property
    def is_successful(self) -> bool:
        """Check if compression was successful"""
```

### CompressionPattern

A single compression pattern.

```python
@dataclass
class CompressionPattern:
    original: str
    compressed: str
    pattern_type: PatternType
    priority: int = 500
    savings: int              # Calculated automatically
    case_sensitive: bool = False
```

### PatternType

Types of compression patterns.

```python
class PatternType(Enum):
    PHRASE = "phrase"          # Multi-word phrases
    COMPOUND = "compound"      # Compound words
    WORD = "word"             # Single words
    ABBREVIATION = "abbrev"   # Common abbreviations
```

## Context Parser

Parse document structure for context-aware compression.

```python
from neuralsemantic.src.parser import ContextParser, ContentType

parser = ContextParser()

# Parse document structure
context_map = parser.parse_document(text)

# Extract sections with types
sections = parser.extract_sections(text)
for content, content_type, start, end in sections:
    compression_level = parser.get_compression_level(content_type)
    print(f"{content_type.value}: {compression_level}")
```

## Pattern File Format

Patterns can be loaded from JSON files:

```json
{
  "version": "1.0",
  "patterns": [
    {
      "original": "artificial intelligence",
      "compressed": "ai",
      "type": "compound",
      "priority": 900,
      "case_sensitive": false
    },
    {
      "original": "machine learning",
      "compressed": "ml",
      "type": "compound", 
      "priority": 850
    }
  ]
}
```

## Best Practices

### 1. Pattern Priority

- 900+: Critical domain terms
- 700-899: Common technical terms
- 500-699: Standard abbreviations
- 300-499: Aggressive compressions

### 2. Context Awareness

Different content types receive different compression levels:

- **Headers**: Light compression (readability)
- **Code blocks**: No compression (preserve syntax)
- **Lists**: Aggressive compression (maximum savings)
- **Paragraphs**: Normal compression

### 3. Quality Control

Monitor quality scores and warnings:

```python
if result.quality_score < 0.7:
    print("Warning: Low quality compression")
    for warning in result.warnings:
        print(f"  - {warning}")
```

### 4. Caching

Use caching for repeated compressions:

```python
# Enable cache (default)
engine = NeuralSemanticEngine(enable_cache=True)

# Disable for testing
engine = NeuralSemanticEngine(enable_cache=False)
```

## Example Usage

```python
from neuralsemantic import NeuralSemanticEngine

# Initialize engine
engine = NeuralSemanticEngine()

# Sample text
text = """
# Project Documentation

This project implements a machine learning model for natural language processing
tasks. The implementation includes authentication, authorization, and 
comprehensive error handling mechanisms.

## Features

- Real-time processing with automatic optimization
- Desktop application with user-friendly interface
- Integration with multiple external systems
"""

# Compress
result = engine.compress(text)

print(f"Original: {result.original_tokens} tokens")
print(f"Compressed: {result.compressed_tokens} tokens")
print(f"Reduction: {result.token_reduction:.1%}")
print(f"Time: {result.compression_time_ms:.1f}ms")

# Show compressed text
print("\nCompressed text:")
print(result.compressed_text)
```

## Error Handling

```python
try:
    result = engine.compress(text)
    if not result.is_successful:
        print("Compression failed or insufficient reduction")
except Exception as e:
    print(f"Error during compression: {e}")
```

## Performance Tips

1. **Batch Processing**: Process multiple documents together
2. **Pattern Optimization**: Add domain-specific patterns
3. **Cache Management**: Clear cache periodically for fresh results
4. **Memory Usage**: Use streaming for very large documents

## Integration

### With MCPLoop

```python
from neuralsemantic import NeuralSemanticEngine

engine = NeuralSemanticEngine()
result = engine.compress(context)
# Use result.compressed_text with Claude
```

### Standalone CLI

```bash
neuralsemantic compress input.txt -o output.txt --stats
neuralsemantic analyze document.md
neuralsemantic patterns export patterns.json
```