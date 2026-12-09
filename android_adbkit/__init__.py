# android_adbkit/__init__.py
from android_adbkit.core import cache
from android_adbkit.adb import AdbHandle
from android_adbkit.core.paths import resolve_storage_path
from android_adbkit.core.installer import install_platform_tools
from android_adbkit.core.platform_detect import detect_os, detect_arch





def get_adb(download_path: str=None, auto_update: bool=True, version: str=None, cache_ttl: float=cache.DEFAULT_CACHE_TTL_SECONDS):
    os_name = detect_os()
    arch_name = detect_arch()
    storage_path = resolve_storage_path(os_name, download_path)

    result_path = install_platform_tools(
        storage_path = storage_path,
        os_name = os_name,
        arch_name = arch_name,
        version = version,
        auto_update = auto_update,
        cache_ttl = cache_ttl,
    )

    if result_path is None:
        return None


    return AdbHandle(result_path)


def clear_cache():
    cache.clear_cached()