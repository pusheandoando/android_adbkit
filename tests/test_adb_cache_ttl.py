# tests/test_adb_cache_ttl.py
import time

from android_adbkit import get_adb, clear_cache





if __name__ == '__main__':
    try:
        clear_cache()

        first_call_start = time.monotonic()
        adb_first = get_adb(auto_update=True, cache_ttl=60.0)
        first_call_duration = time.monotonic() - first_call_start

        second_call_start = time.monotonic()
        adb_second = get_adb(auto_update=True, cache_ttl=60.0)
        second_call_duration = time.monotonic() - second_call_start

        if adb_first != adb_second:
            print("[TEST Error]")
            print("The cached call returned a different adb path than the first call.")
        elif second_call_duration >= first_call_duration:
            print("[TEST Error]")
            print("The cached call was not faster than the first resolution.")
        else:
            print("[TEST OK]")
            print(f"First call: {first_call_duration:.4f}s, cached call: {second_call_duration:.4f}s")
    except Exception as error_log:
        print("[TEST Error]")
        print(error_log)