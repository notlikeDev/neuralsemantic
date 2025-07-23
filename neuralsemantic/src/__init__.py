"""Neural Semantic Compiler - Intelligent semantic compression for LLM optimization"""

__version__ = "1.0.0"
__author__ = "Neural Semantic Team"
__email__ = "contact@neurosemantic.tech"

from .engine import NeuralSemanticEngine
from .patterns import PatternManager
from .metrics import CompressionMetrics

__all__ = ["NeuralSemanticEngine", "PatternManager", "CompressionMetrics"]