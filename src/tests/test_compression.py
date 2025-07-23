#!/usr/bin/env python3
"""Test compression to debug pattern application"""

from src.core.compressor import MCPLoopCompressor
from src.core.semantic_analyzer import SemanticAnalyzer

# Test text
test_text = """# SCREEP - Social Media Content Extraction & Export Platform

## Project Overview
SCREEP is a desktop application for collecting and processing social media content to create high-quality training datasets for Large Language Models (LLMs)."""

# Initialize components
analyzer = SemanticAnalyzer()
compressor = MCPLoopCompressor()

# Load semantic dictionary
semantic_dict = analyzer.load_language_dictionary()
compressor.set_semantic_dictionary(semantic_dict)

print(f"Loaded {len(semantic_dict)} patterns")
print("\nChecking key patterns:")
for pattern in ["SCREEP - Social Media Content Extraction & Export Platform", 
                "desktop application",
                "social media content",
                "high-quality training datasets",
                "Large Language Models"]:
    if pattern in semantic_dict:
        print(f"  ✓ '{pattern}' -> '{semantic_dict[pattern]}'")
    else:
        print(f"  ✗ '{pattern}' not found")

# Compress
result = compressor.compress(test_text, use_cache=False)

print(f"\nOriginal ({result['metrics']['original_tokens']} tokens):")
print(test_text)
print(f"\nCompressed ({result['metrics']['compressed_tokens']} tokens, {result['metrics']['token_reduction']}% reduction):")
print(result['compressed'])