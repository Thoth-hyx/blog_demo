import os
import gc
import psutil
import logging
import asyncio
from datetime import datetime
from typing import Optional, Callable, Any
from functools import wraps
from dataclasses import dataclass
from collections import OrderedDict
import threading

logger = logging.getLogger(__name__)

MEMORY_THRESHOLD_MB = 100
ALERT_THRESHOLD_MB = 150
CACHE_MAX_SIZE = 100
CACHE_TTL_SECONDS = 300


@dataclass
class MemoryMetrics:
    timestamp: datetime
    rss_mb: float
    vms_mb: float
    percent: float
    available_mb: float


@dataclass
class CacheEntry:
    value: Any
    created_at: datetime
    access_count: int = 0
    size_bytes: int = 0


class MemoryMonitor:
    def __init__(self, threshold_mb: float = MEMORY_THRESHOLD_MB, alert_threshold_mb: float = ALERT_THRESHOLD_MB):
        self.threshold_mb = threshold_mb
        self.alert_threshold_mb = alert_threshold_mb
        self._metrics_history: list[MemoryMetrics] = []
        self._alerts: list[dict] = []
        self._lock = threading.Lock()
    
    def get_current_memory_usage(self) -> MemoryMetrics:
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        virtual_memory = psutil.virtual_memory()
        
        metrics = MemoryMetrics(
            timestamp=datetime.now(),
            rss_mb=memory_info.rss / (1024 * 1024),
            vms_mb=memory_info.vms / (1024 * 1024),
            percent=process.memory_percent(),
            available_mb=virtual_memory.available / (1024 * 1024)
        )
        
        with self._lock:
            self._metrics_history.append(metrics)
            if len(self._metrics_history) > 1000:
                self._metrics_history = self._metrics_history[-500:]
        
        return metrics
    
    def check_memory_threshold(self) -> dict:
        metrics = self.get_current_memory_usage()
        
        result = {
            "within_threshold": True,
            "current_mb": metrics.rss_mb,
            "threshold_mb": self.threshold_mb,
            "alert": None
        }
        
        if metrics.rss_mb > self.alert_threshold_mb:
            alert = {
                "level": "critical",
                "message": f"Memory usage critical: {metrics.rss_mb:.2f}MB exceeds alert threshold of {self.alert_threshold_mb}MB",
                "timestamp": metrics.timestamp.isoformat(),
                "metrics": {
                    "rss_mb": metrics.rss_mb,
                    "vms_mb": metrics.vms_mb,
                    "percent": metrics.percent
                }
            }
            with self._lock:
                self._alerts.append(alert)
            result["alert"] = alert
            result["within_threshold"] = False
            logger.critical(alert["message"])
            
        elif metrics.rss_mb > self.threshold_mb:
            alert = {
                "level": "warning",
                "message": f"Memory usage high: {metrics.rss_mb:.2f}MB exceeds threshold of {self.threshold_mb}MB",
                "timestamp": metrics.timestamp.isoformat(),
                "metrics": {
                    "rss_mb": metrics.rss_mb,
                    "vms_mb": metrics.vms_mb,
                    "percent": metrics.percent
                }
            }
            with self._lock:
                self._alerts.append(alert)
            result["alert"] = alert
            result["within_threshold"] = False
            logger.warning(alert["message"])
        
        return result
    
    def get_metrics_history(self, limit: int = 100) -> list[dict]:
        with self._lock:
            return [
                {
                    "timestamp": m.timestamp.isoformat(),
                    "rss_mb": m.rss_mb,
                    "vms_mb": m.vms_mb,
                    "percent": m.percent,
                    "available_mb": m.available_mb
                }
                for m in self._metrics_history[-limit:]
            ]
    
    def get_alerts(self, limit: int = 50) -> list[dict]:
        with self._lock:
            return self._alerts[-limit:]
    
    def clear_alerts(self):
        with self._lock:
            self._alerts.clear()


class LRUCache:
    def __init__(self, max_size: int = CACHE_MAX_SIZE, ttl_seconds: int = CACHE_TTL_SECONDS):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            if key not in self._cache:
                self._misses += 1
                return None
            
            entry = self._cache[key]
            
            age = (datetime.now() - entry.created_at).total_seconds()
            if age > self.ttl_seconds:
                del self._cache[key]
                self._misses += 1
                return None
            
            entry.access_count += 1
            self._cache.move_to_end(key)
            self._hits += 1
            return entry.value
    
    def set(self, key: str, value: Any, size_bytes: int = 0):
        with self._lock:
            if key in self._cache:
                del self._cache[key]
            
            while len(self._cache) >= self.max_size:
                self._cache.popitem(last=False)
            
            self._cache[key] = CacheEntry(
                value=value,
                created_at=datetime.now(),
                access_count=0,
                size_bytes=size_bytes
            )
    
    def delete(self, key: str) -> bool:
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False
    
    def clear(self):
        with self._lock:
            self._cache.clear()
    
    def invalidate_pattern(self, pattern: str):
        with self._lock:
            keys_to_delete = [k for k in self._cache.keys() if pattern in k]
            for key in keys_to_delete:
                del self._cache[key]
    
    def get_stats(self) -> dict:
        with self._lock:
            total_requests = self._hits + self._misses
            hit_rate = (self._hits / total_requests * 100) if total_requests > 0 else 0
            
            total_size = sum(entry.size_bytes for entry in self._cache.values())
            
            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate_percent": round(hit_rate, 2),
                "total_size_bytes": total_size,
                "ttl_seconds": self.ttl_seconds
            }


def memory_monitored(func: Callable) -> Callable:
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        monitor = get_memory_monitor()
        before = monitor.get_current_memory_usage()
        
        try:
            result = await func(*args, **kwargs)
            return result
        finally:
            after = monitor.get_current_memory_usage()
            delta = after.rss_mb - before.rss_mb
            
            if delta > 10:
                logger.warning(
                    f"Memory increase detected in {func.__name__}: "
                    f"{delta:.2f}MB (before: {before.rss_mb:.2f}MB, after: {after.rss_mb:.2f}MB)"
                )
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        monitor = get_memory_monitor()
        before = monitor.get_current_memory_usage()
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            after = monitor.get_current_memory_usage()
            delta = after.rss_mb - before.rss_mb
            
            if delta > 10:
                logger.warning(
                    f"Memory increase detected in {func.__name__}: "
                    f"{delta:.2f}MB (before: {before.rss_mb:.2f}MB, after: {after.rss_mb:.2f}MB)"
                )
    
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    return sync_wrapper


def optimized_gc():
    collected = gc.collect()
    logger.info(f"Garbage collection completed: {collected} objects collected")
    return collected


_memory_monitor: Optional[MemoryMonitor] = None
_cache: Optional[LRUCache] = None


def get_memory_monitor() -> MemoryMonitor:
    global _memory_monitor
    if _memory_monitor is None:
        _memory_monitor = MemoryMonitor()
    return _memory_monitor


def get_cache() -> LRUCache:
    global _cache
    if _cache is None:
        _cache = LRUCache()
    return _cache


def init_memory_system():
    get_memory_monitor()
    get_cache()
    logger.info("Memory system initialized")
