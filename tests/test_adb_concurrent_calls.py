# tests/test_adb_concurrent_calls.py
import threading

from android_adbkit import get_adb, clear_cache





def _resolve_adb(results, index):
    try:
        results[index] = get_adb(auto_update=True)
    except Exception as error_log:
        results[index] = error_log





if __name__ == '__main__':
    clear_cache()

    thread_count = 8
    results = [None] * thread_count
    threads = [threading.Thread(target=_resolve_adb, args=(results, index)) for index in range(thread_count)]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    failures = [result for result in results if isinstance(result, Exception)]

    if failures:
        print("[TEST Error]")
        for failure in failures:
            print(failure)
    elif any(result is None for result in results):
        print("[TEST Error]")
        print("At least one concurrent call to get_adb() returned None.")
    elif len(set(results)) != 1:
        print("[TEST Error]")
        print("Concurrent calls resolved to different adb paths:")
        print(set(results))
    else:
        adb = results[0]

        print("[TEST OK]")
        print(f"All {thread_count} concurrent calls resolved to: {adb}")
        print(f"ADB version: {adb.version()}")