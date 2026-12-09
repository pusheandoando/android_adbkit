# android_adbkit/core/cache.py
import os
import time
import threading





DEFAULT_CACHE_TTL_SECONDS = 300.0

_cache_lock = threading.Lock()
_cache_entries = {}





def make_cache_key(storage_path, version):
    return (os.path.abspath(storage_path), version)


def get_cached(cache_key, cache_ttl):
    if cache_ttl <= 0:
        return None

    with _cache_lock:
        entry = _cache_entries.get(cache_key)

    if entry is None:
        return None

    handle, resolved_at = entry

    if time.monotonic() - resolved_at > cache_ttl:
        return None


    return handle


def set_cached(cache_key, handle):
    with _cache_lock:
        _cache_entries[cache_key] = (handle, time.monotonic())


def clear_cached():
    with _cache_lock:
        _cache_entries.clear()