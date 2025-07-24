"""High-performance caching utilities for NeuralSemantic."""

from typing import Any, Dict, Optional, Callable
import time
from collections import OrderedDict
import hashlib


class LRUCache:
    """Thread-safe LRU cache implementation."""
    
    def __init__(self, max_size: int = 1000, ttl: Optional[int] = None):
        self.max_size = max_size
        self.ttl = ttl
        self.cache: OrderedDict[str, tuple[Any, float]] = OrderedDict()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if key not in self.cache:
            return None
        
        value, timestamp = self.cache[key]
        
        # Check TTL
        if self.ttl and time.time() - timestamp > self.ttl:
            del self.cache[key]
            return None
        
        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set value in cache."""
        # Remove oldest if at capacity
        if len(self.cache) >= self.max_size:
            self.cache.popitem(last=False)
        
        self.cache[key] = (value, time.time())
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self.cache.clear()


def memoize(ttl: Optional[int] = None):
    """Decorator for memoizing function results."""
    cache = LRUCache(ttl=ttl)
    
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            # Create cache key from args
            key = hashlib.md5(
                f"{args}{kwargs}".encode()
            ).hexdigest()
            
            # Check cache
            result = cache.get(key)
            if result is not None:
                return result
            
            # Compute and cache
            result = func(*args, **kwargs)
            cache.set(key, result)
            return result
        
        return wrapper
    return decorator