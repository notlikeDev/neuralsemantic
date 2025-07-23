#!/usr/bin/env python3
"""Test advanced compression with mathematical logic"""

from src.core.compressor import MCPLoopCompressor
from src.core.semantic_analyzer import SemanticAnalyzer

# Test cases based on mathematical analysis
test_cases = [
    # Test 1: Title compression
    ("### Instaloader Integration", "### IL_Integ"),
    
    # Test 2: Complex phrase with underscores
    ("Instagram profile scraper implementation handles authentication session management",
     "insta_profile_scraper_impl handles_auth_sess_mgmt"),
    
    # Test 3: Token reduction through composition
    ("Build a production-ready desktop application for extracting social media content",
     "Bld a prod-dsktp-app 4 xtrct-sm-cnt"),
    
    # Test 4: Maintaining structure
    ("### Phase 1: Foundation (Week 1-2)", "### P1:Found (W1-2)")
]

# Initialize
analyzer = SemanticAnalyzer()
compressor = MCPLoopCompressor()
semantic_dict = analyzer.load_language_dictionary()
compressor.set_semantic_dictionary(semantic_dict)

print("=" * 60)
print("ADVANCED COMPRESSION TEST - Mathematical Logic Validation")
print("=" * 60)

for original, expected in test_cases:
    result = compressor.compress(original, use_cache=False)
    compressed = result['compressed'].strip()
    
    print(f"\nOriginal ({len(original.split())} tokens): {original}")
    print(f"Expected: {expected}")
    print(f"Got:      {compressed}")
    print(f"Match: {'✓' if compressed == expected else '✗'}")
    print(f"Reduction: {result['metrics']['token_reduction']}%")

# Test reversibility
print("\n" + "=" * 60)
print("REVERSIBILITY TEST")
print("=" * 60)

# Create reverse dictionary
reverse_dict = {}
for category, mappings in semantic_dict.items():
    if isinstance(mappings, dict):
        for orig, comp in mappings.items():
            if comp:  # Skip empty replacements
                reverse_dict[comp] = orig

test_compressed = "insta_profile_scraper_impl handles_auth_sess_mgmt"
print(f"\nCompressed: {test_compressed}")

# Simple decompression simulation
decompressed = test_compressed
for comp, orig in sorted(reverse_dict.items(), key=lambda x: len(x[0]), reverse=True):
    if comp in decompressed:
        decompressed = decompressed.replace(comp, orig)

print(f"Decompressed: {decompressed}")

# Token analysis
print("\n" + "=" * 60)
print("TOKEN ANALYSIS")
print("=" * 60)

original_phrase = "Instagram profile scraper implementation handles authentication session management"
compressed_phrase = "insta_profile_scraper_impl handles_auth_sess_mgmt"

print(f"\nOriginal: {original_phrase}")
print(f"Original tokens: {original_phrase.split()}")
print(f"Token count: {len(original_phrase.split())}")

print(f"\nCompressed: {compressed_phrase}")
print(f"Compressed tokens: {compressed_phrase.split()}")
print(f"Token count: {len(compressed_phrase.split())}")

print(f"\nToken reduction: {(1 - len(compressed_phrase.split())/len(original_phrase.split())) * 100:.1f}%")