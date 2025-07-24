"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path
import tempfile
import shutil


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_path = tempfile.mkdtemp()
    yield Path(temp_path)
    shutil.rmtree(temp_path)


@pytest.fixture
def sample_text():
    """Sample text for compression tests."""
    return """
    The quick brown fox jumps over the lazy dog.
    This is a sample text for testing compression algorithms.
    It contains multiple sentences and various patterns.
    """


@pytest.fixture
def mock_patterns():
    """Mock patterns for testing."""
    return [
        {"id": "1", "regex": r"\bthe\b", "replacement": "t", "priority": 1},
        {"id": "2", "regex": r"\band\b", "replacement": "&", "priority": 2},
        {"id": "3", "regex": r"\s+", "replacement": " ", "priority": 3}
    ]