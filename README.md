# Android ADB Kit (android_adbkit)
Automated ADB (Android Platform-Tools) downloader and manager. Handles downloading, caching, and version-matching of the official Android platform-tools package so you can skip manual Android Studio setup and PATH configuration.





## Supported Platforms
| Platform | Status |
|---|---|
| Windows | Supported |
| Linux | Supported |
| macOS | Supported |


## Supported Architectures
| Architecture | Status |
|---|---|
| x86_64 / amd64 | Supported |
| arm64 / aarch64 | Supported |





## Installation
```bash
pip3 install --upgrade git+https://github.com/pusheandoando/android_adbkit.git
```


## Usage
```python
from android_adbkit import get_adb

adb = get_adb()

print(adb)
# ~/.android_adbkit/platform-tools/adb
```

```python
import subprocess
from android_adbkit import get_adb

adb = get_adb()

subprocess.run([adb, "devices"])
```


### Checking the installed version
```python
adb = get_adb()

print(adb.version())
```


### Auto-updating to the latest version
```python
adb = get_adb(auto_update=True)
```


### Requesting a specific version
```python
adb = get_adb(version="35.0.2")
```


### Custom download path
```python
adb = get_adb(
    download_path = "/custom/path",
    auto_update = True
)
```


The folder must already exist. It is never created automatically: if it does not exist, `get_adb` raises a `FileNotFoundError`. When `download_path` is omitted, the default location described in Storage is created as needed.


### Concurrency and caching
`get_adb()` is safe to call from multiple threads or processes at the same time, including with `auto_update=True`: a lock file under the storage directory serializes the version check and the install, and a new version is staged in a temporary folder and only swapped into place once the download and extraction fully succeed.

A successfully resolved adb path is also cached in memory for `cache_ttl` seconds (300 by default), so repeated calls from the same process return immediately without checking the network or the filesystem:
```python
adb = get_adb(auto_update=True, cache_ttl=60)
```

Use `cache_ttl=0` to disable caching, or call `clear_cache()` to drop the cached result manually:
```python
from android_adbkit import get_adb, clear_cache

clear_cache()
adb = get_adb(auto_update=True)
```





### Parameters
| Parameter | Type | Default | Description |
|---|---|---|---|
| `download_path` | `str` | `None` | Existing folder where platform-tools are stored. It is never created automatically: a `FileNotFoundError` is raised if it does not exist |
| `version` | `str` | `None` | Specific platform-tools version to install, in `MAJOR.MINOR.MICRO` format (e.g. `"35.0.2"`) |
| `auto_update` | `bool` | `True` | Download platform-tools only when they are missing or a newer stable version is available |
| `cache_ttl` | `float` | `300.0` | Seconds to keep a successfully resolved adb path cached in memory; within this window, repeated calls return immediately without checking the network or the filesystem. Use `0` to disable caching |

Returns an `AdbHandle` (a string subclass pointing to the adb binary path), or `None` if the download or installation fails.
