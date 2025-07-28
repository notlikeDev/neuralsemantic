"""
Neural Semantic Compiler - The first compiler for neural communication

Reduce LLM costs by 60-70% while preserving 100% semantic meaning.
"""

from .core.compiler import NeuralSemanticCompiler
from .core.types import CompressionResult, CompressionLevel, CompressionContext
from .core.exceptions import CompressionError, PatternConflictError, QualityError
from .core.config import CompilerConfig, DatabaseConfig, VectorConfig, CompressionConfig

__version__ = "1.0.0"
__author__ = "Brenner Cruvinel"
__email__ = "brenner@notlikeus.tech"
__homepage__ = "https://neurosemantic.tech"

__all__ = [
    "NeuralSemanticCompiler",
    "CompressionResult", 
    "CompressionLevel",
    "CompressionContext",
    "CompressionError",
    "PatternConflictError", 
    "QualityError",
    "CompilerConfig",
    "DatabaseConfig",
    "VectorConfig", 
    "CompressionConfig",
]