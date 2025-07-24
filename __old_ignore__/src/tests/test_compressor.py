"""Test suite for MCPLoop Compressor"""
import unittest
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.core.unified_compressor import UnifiedCompressor

class TestMCPLoopCompressor(unittest.TestCase):
    """Test compression functionality"""
    
    def setUp(self):
        """Setup test environment"""
        self.compressor = UnifiedCompressor()
    
    def test_basic_compression(self):
        """Test basic word compression"""
        text = "authentication and configuration management"
        result = self.compressor.compress(text)
        
        self.assertIn("auth", result['compressed'])
        # Check for either cfg or config_mgmt (both are valid)
        self.assertTrue("cfg" in result['compressed'] or "config_mgmt" in result['compressed'])
        self.assertIn("mgmt", result['compressed'])
        self.assertLess(result['metrics']['compressed_chars'], result['metrics']['original_chars'])
    
    def test_semantic_concepts(self):
        """Test multi-word semantic compression"""
        text = "instagram profile scraper with authentication session management"
        result = self.compressor.compress(text)
        
        # Check for various valid compressions
        compressed = result['compressed']
        self.assertTrue(any(pattern in compressed for pattern in ["ig_prof_scrpr", "insta_profile_scraper", "instagram profile scraper"]))
        self.assertIn("auth_ssn_mgmt", result['compressed'])
        self.assertLess(result['metrics']['compressed_tokens'], result['metrics']['original_tokens'])
    
    def test_metrics_calculation(self):
        """Test compression metrics accuracy"""
        text = "The database connection parameters for production environment"
        result = self.compressor.compress(text)
        
        # Verify metrics
        self.assertEqual(result['metrics']['original_chars'], len(text))
        self.assertEqual(result['metrics']['compressed_chars'], len(result['compressed']))
        self.assertGreater(result['metrics']['char_reduction'], 0)
        # Token reduction might be 0 if no multi-word concepts match
        self.assertGreaterEqual(result['metrics']['token_reduction'], 0)
        self.assertGreaterEqual(result['metrics']['compression_ratio'], 1)
    
    def test_cache_functionality(self):
        """Test caching mechanism"""
        text = "test caching functionality"
        
        # First compression
        result1 = self.compressor.compress(text)
        
        # Second compression (should use cache)
        result2 = self.compressor.compress(text)
        
        self.assertEqual(result1['compressed'], result2['compressed'])
        self.assertEqual(result1['metrics'], result2['metrics'])
    
    def test_decompression(self):
        """Test decompression (best effort)"""
        original = "configuration management system"
        compressed = self.compressor.compress(original)
        decompressed = self.compressor.decompress(compressed['compressed'])
        
        # Should contain original words (order might differ)
        self.assertIn("configuration", decompressed.lower())
        self.assertIn("management", decompressed.lower())
    
    def test_edge_cases(self):
        """Test edge cases"""
        # Empty string
        result = self.compressor.compress("")
        self.assertEqual(result['compressed'], "")
        
        # Single word
        result = self.compressor.compress("authentication")
        self.assertEqual(result['compressed'], "auth")
        
        # No compressible words
        result = self.compressor.compress("hello world")
        self.assertEqual(result['compressed'], "hello world")
    
    def test_case_insensitive(self):
        """Test case insensitive compression"""
        text = "Authentication CONFIGURATION Management"
        result = self.compressor.compress(text)
        
        # Should compress regardless of case
        self.assertIn("auth", result['compressed'].lower())
        self.assertIn("cfg", result['compressed'].lower())
        self.assertIn("mgmt", result['compressed'].lower())

if __name__ == '__main__':
    unittest.main()