# android_adbkit/core/installer.py
import os
import shutil
import zipfile
import requests
import subprocess

from android_adbkit.core import cache
from android_adbkit.adb import AdbHandle
from android_adbkit.core import repository
from android_adbkit.core.downloader import download_file
from android_adbkit.core.lock import acquire_install_lock
from android_adbkit.core.archive_extract import extract_zip
from android_adbkit.core.install_state import read_installed_version, write_installed_version
from android_adbkit.core.paths import platform_tools_dir, adb_binary_path, staging_dir, iter_stale_staging_dirs





def _get_installed_version(tools_dir, binary_path):
    if not os.path.exists(binary_path):
        return None

    recorded_version = read_installed_version(tools_dir)

    if recorded_version:
        return recorded_version

    try:
        return AdbHandle(binary_path).revision()
    except RuntimeError:
        return None


def _resolve_target(os_name, version):
    if version:
        print(f" - Resolving download URL for version {version}...")

        return version, repository.resolve_specific_version_url(os_name, version)

    print(" - Resolving latest stable platform-tools release...")


    return repository.resolve_latest_release(os_name)


def _make_binary_executable(binary_path, os_name):
    if os_name != "windows":
        os.chmod(binary_path, 0o755)


def _clean_stale_staging_dirs(storage_path):
    for stale_dir in iter_stale_staging_dirs(storage_path):
        shutil.rmtree(stale_dir, ignore_errors=True)


def _stop_running_server(binary_path):
    if not os.path.exists(binary_path):
        return

    try:
        subprocess.run([binary_path, "kill-server"], capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        pass


def _stage_and_swap(storage_path, tools_dir, binary_path, os_name, download_url, target_version):
    staging_root = staging_dir(storage_path)

    try:
        os.makedirs(staging_root, exist_ok=True)

        zip_path = os.path.join(staging_root, "platform-tools.zip")

        print(f" - Downloading from: {download_url}")
        download_file(download_url, zip_path)

        print(" - Extracting...")
        extract_zip(zip_path, staging_root)

        staged_tools_dir = os.path.join(staging_root, "platform-tools")
        staged_binary_path = os.path.join(staged_tools_dir, os.path.basename(binary_path))

        if not os.path.exists(staged_binary_path):
            print(f" [!!] Extraction completed but binary was not found at: {staged_binary_path}")
            return None

        _make_binary_executable(staged_binary_path, os_name)
        write_installed_version(staged_tools_dir, target_version)

        _stop_running_server(binary_path)

        if os.path.isdir(tools_dir):
            print(" - Removing previous installation...")
            shutil.rmtree(tools_dir)

        os.replace(staged_tools_dir, tools_dir)
    except (requests.RequestException, zipfile.BadZipFile, OSError) as e:
        print(f" [!!] Installation failed: {e}")
        return None
    finally:
        shutil.rmtree(staging_root, ignore_errors=True)

    print(f" - ADB installed at: {binary_path}")


    return binary_path


def _install_locked(storage_path, os_name, arch_name, version, auto_update):
    tools_dir = platform_tools_dir(storage_path)
    binary_path = adb_binary_path(storage_path, os_name)

    _clean_stale_staging_dirs(storage_path)

    installed_version = _get_installed_version(tools_dir, binary_path)

    if installed_version and not version and not auto_update:
        return binary_path

    print('\n')
    print(f"[ Android Platform-Tools ({os_name}, {arch_name}) ]")

    try:
        target_version, download_url = _resolve_target(os_name, version)
    except (RuntimeError, requests.RequestException) as e:
        print(f" [!!] {e}")

        if installed_version and not version:
            print(f" - Keeping the installed version {installed_version}.")
            return binary_path

        return None

    print(f" - Resolved version: {target_version}")

    if installed_version == target_version:
        print(f" - Platform-tools {target_version} already installed, nothing to do.")
        return binary_path

    if installed_version:
        print('\n')
        print("( Version mismatch detected )")
        print(f" - Installed version: {installed_version}")
        print(f" - Target version: {target_version}")


    return _stage_and_swap(storage_path, tools_dir, binary_path, os_name, download_url, target_version)


def install_platform_tools(storage_path, os_name, arch_name, version=None, auto_update=True, cache_ttl=cache.DEFAULT_CACHE_TTL_SECONDS):
    cache_key = cache.make_cache_key(storage_path, version)
    cached_result = cache.get_cached(cache_key, cache_ttl)

    if cached_result is not None:
        return cached_result

    os.makedirs(storage_path, exist_ok=True)

    with acquire_install_lock(storage_path):
        result_path = _install_locked(storage_path, os_name, arch_name, version, auto_update)

    if result_path is not None:
        cache.set_cached(cache_key, result_path)


    return result_path