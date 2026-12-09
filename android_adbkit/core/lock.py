# android_adbkit/core/lock.py
import os
import time
import contextlib

try:
    import fcntl
except ImportError:
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None





_LOCK_FILE_NAME = ".android_adbkit.lock"
_WINDOWS_LOCK_POLL_SECONDS = 0.5
_WINDOWS_LOCK_TIMEOUT_SECONDS = 600





def _lock_file_path(storage_path):
    return os.path.join(storage_path, _LOCK_FILE_NAME)


def _lock_posix(lock_file):
    fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)


def _unlock_posix(lock_file):
    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _lock_windows(lock_file):
    lock_file.seek(0)
    deadline = time.monotonic() + _WINDOWS_LOCK_TIMEOUT_SECONDS

    while True:
        try:
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            return
        except OSError:
            if time.monotonic() >= deadline:
                raise RuntimeError("[android_adbkit] timed out waiting for another process to release the install lock.")
            
            time.sleep(_WINDOWS_LOCK_POLL_SECONDS)


def _unlock_windows(lock_file):
    lock_file.seek(0)
    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)


@contextlib.contextmanager
def acquire_install_lock(storage_path):
    lock_file = open(_lock_file_path(storage_path), "a+")

    try:
        if fcntl is not None:
            _lock_posix(lock_file)
        elif msvcrt is not None:
            _lock_windows(lock_file)

        yield
    finally:
        try:
            if fcntl is not None:
                _unlock_posix(lock_file)
            elif msvcrt is not None:
                _unlock_windows(lock_file)
        finally:
            lock_file.close()