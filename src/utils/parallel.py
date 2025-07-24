"""Parallel processing utilities for performance optimization."""

import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from typing import List, Callable, Any, Optional
import multiprocessing as mp


class ParallelProcessor:
    """Efficient parallel processing for CPU-bound tasks."""
    
    def __init__(self, num_workers: Optional[int] = None):
        self.num_workers = num_workers or mp.cpu_count()
        self.process_pool = ProcessPoolExecutor(max_workers=self.num_workers)
        self.thread_pool = ThreadPoolExecutor(max_workers=self.num_workers * 2)
    
    def map_parallel(self, func: Callable, items: List[Any]) -> List[Any]:
        """Process items in parallel using process pool."""
        with self.process_pool as pool:
            futures = [pool.submit(func, item) for item in items]
            return [f.result() for f in futures]
    
    async def map_async(self, func: Callable, items: List[Any]) -> List[Any]:
        """Process items asynchronously."""
        tasks = [asyncio.create_task(func(item)) for item in items]
        return await asyncio.gather(*tasks)
    
    def batch_process(self, func: Callable, items: List[Any], batch_size: int = 100) -> List[Any]:
        """Process items in batches for memory efficiency."""
        results = []
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            batch_results = self.map_parallel(func, batch)
            results.extend(batch_results)
        return results
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.process_pool.shutdown()
        self.thread_pool.shutdown()


def chunked_processing(items: List[Any], chunk_size: int = 1000):
    """Generator for processing large datasets in chunks."""
    for i in range(0, len(items), chunk_size):
        yield items[i:i + chunk_size]