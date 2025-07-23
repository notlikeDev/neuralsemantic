#!/usr/bin/env python3
"""Test compression with capitalized words"""

from src.core.compressor import MCPLoopCompressor
from src.core.semantic_analyzer import SemanticAnalyzer

# Test text with capitalized words
test_text = """### Phase 1: Foundation
- [ ] Setup Tauri project structure with Rust backend
- [ ] Configure React frontend with TypeScript
- [x] Implement SQLite database with schema migrations
- [ ] Create basic dark theme UI framework

### Phase 2: Authentication & Session Management
- [x] Implement secure credential storage using OS keyring
- [ ] Build authentication flow for Instagram"""

# Initialize components
analyzer = SemanticAnalyzer()
compressor = MCPLoopCompressor()

# Load semantic dictionary
semantic_dict = analyzer.load_language_dictionary()
compressor.set_semantic_dictionary(semantic_dict)

# Compress
result = compressor.compress(test_text, use_cache=False)

print(f"Original ({result['metrics']['original_tokens']} tokens):")
print(test_text)
print(f"\nCompressed ({result['metrics']['compressed_tokens']} tokens, {result['metrics']['token_reduction']}% reduction):")
print(result['compressed'])