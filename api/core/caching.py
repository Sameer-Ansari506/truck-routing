import threading
from collections.abc import Callable

from django.core.cache import BaseCache

_locks: dict[str, threading.Lock] = {}
_locks_guard = threading.Lock()


def _lock_for(key: str) -> threading.Lock:
    with _locks_guard:
        return _locks.setdefault(key, threading.Lock())


def get_or_compute[T](cache: BaseCache, key: str, ttl_seconds: int, compute: Callable[[], T]) -> T:
    """Return the cached value, computing it at most once per key at a time.

    The trip plan and the corridor forecast are requested in parallel and need
    the same routes; the per-key lock stops both from calling the provider.
    """
    cached = cache.get(key)
    if cached is not None:
        return cached
    with _lock_for(key):
        cached = cache.get(key)
        if cached is not None:
            return cached
        value = compute()
        cache.set(key, value, ttl_seconds)
        return value
