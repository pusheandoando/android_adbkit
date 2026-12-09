# tests/test_adb_custom_path.py
import os
import tempfile

from android_adbkit import get_adb





if __name__ == '__main__':
    missing_path = os.path.join(tempfile.gettempdir(), "android_adbkit_missing_folder")

    try:
        get_adb(download_path=missing_path)
        print("[TEST Error]")
        print("Expected a FileNotFoundError for a download path that does not exist.")
    except FileNotFoundError as error_log:
        print("[TEST OK]")
        print(error_log)