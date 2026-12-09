# android_adbkit/core/paths.py
import os
import uuid





_STORAGE_DIR_NAME = "android_adbkit"
_STAGING_DIR_PREFIX = ".platform-tools-staging-"





def default_storage_path(os_name):
    if os_name == "windows":
        local_app_data = os.environ.get("LOCALAPPDATA")
        
        if local_app_data:
            return os.path.join(local_app_data, _STORAGE_DIR_NAME)
        
        return os.path.join(os.path.expanduser("~"), _STORAGE_DIR_NAME)


    return os.path.join(os.path.expanduser("~"), f".{_STORAGE_DIR_NAME}")


def resolve_storage_path(os_name, custom_path=None):
    if not custom_path:
        return default_storage_path(os_name)

    storage_path = os.path.abspath(os.path.expanduser(custom_path))

    if not os.path.isdir(storage_path):
        raise FileNotFoundError(
            f"[android_adbkit] the download path does not exist: '{storage_path}'. "
            "Create the folder first or omit download_path to use the default location."
        )


    return storage_path


def platform_tools_dir(storage_path):
    return os.path.join(storage_path, "platform-tools")


def adb_binary_path(storage_path, os_name):
    binary_name = "adb.exe" if os_name == "windows" else "adb"
    
    
    return os.path.join(platform_tools_dir(storage_path), binary_name)


def staging_dir(storage_path):
    return os.path.join(storage_path, f"{_STAGING_DIR_PREFIX}{os.getpid()}-{uuid.uuid4().hex}")


def iter_stale_staging_dirs(storage_path):
    if not os.path.isdir(storage_path):
        return

    for entry in os.listdir(storage_path):
        if entry.startswith(_STAGING_DIR_PREFIX):
            yield os.path.join(storage_path, entry)