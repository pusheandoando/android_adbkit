# android_adbkit/core/repository.py
import re
import requests
from urllib.parse import urljoin
import xml.etree.ElementTree as ElementTree





_REPOSITORY_URL = "https://dl.google.com/android/repository/repository2-3.xml"
_VERSIONED_DOWNLOAD_URL = "https://dl.google.com/android/repository/platform-tools_r{version}-{archive_os}.zip"
_PLATFORM_TOOLS_PACKAGE_PATH = "platform-tools"
_STABLE_CHANNEL_REF = "channel-0"
_VERSION_PATTERN = re.compile(r"\d+\.\d+\.\d+")

_HOST_OS_MAP = {
    "windows": "windows",
    "linux": "linux",
    "macos": "macosx",
}

_ARCHIVE_OS_NAMES = {
    "windows": ["win", "windows"],
    "linux": ["linux"],
    "macos": ["darwin"],
}





def resolve_host_os(os_name):
    host_os = _HOST_OS_MAP.get(os_name)

    if not host_os:
        raise RuntimeError(f"[android_adbkit] unsupported platform for repository lookup: '{os_name}'.")


    return host_os


def _resolve_archive_os_names(os_name):
    archive_os_names = _ARCHIVE_OS_NAMES.get(os_name)

    if not archive_os_names:
        raise RuntimeError(f"[android_adbkit] unsupported platform for versioned download: '{os_name}'.")


    return archive_os_names


def _read_stable_version(remote_package):
    revision = remote_package.find("revision")
    if revision is None:
        return None

    if revision.find("preview") is not None:
        return None

    channel_ref = remote_package.find("channelRef")
    if channel_ref is not None and channel_ref.get("ref") != _STABLE_CHANNEL_REF:
        return None

    major = revision.findtext("major", default="0")
    minor = revision.findtext("minor", default="0")
    micro = revision.findtext("micro", default="0")


    return f"{major}.{minor}.{micro}"


def _find_archive_url(remote_package, host_os):
    archives = remote_package.find("archives")
    if archives is None:
        return None

    for archive in archives.findall("archive"):
        if archive.findtext("host-os") != host_os:
            continue

        archive_url = archive.findtext("complete/url")
        if archive_url:
            return urljoin(_REPOSITORY_URL, archive_url)


    return None


def _url_exists(url):
    with requests.get(url, stream=True, timeout=15) as response:
        if response.status_code >= 500:
            response.raise_for_status()


        return response.ok


def resolve_latest_release(os_name):
    host_os = resolve_host_os(os_name)

    response = requests.get(_REPOSITORY_URL, timeout=15)
    response.raise_for_status()

    root = ElementTree.fromstring(response.content)

    for remote_package in root.findall("remotePackage"):
        if remote_package.get("path") != _PLATFORM_TOOLS_PACKAGE_PATH:
            continue

        version = _read_stable_version(remote_package)
        if version is None:
            continue

        download_url = _find_archive_url(remote_package, host_os)
        if download_url is None:
            continue

        return version, download_url


    raise RuntimeError(f"[android_adbkit] no stable platform-tools release found in the repository for '{os_name}'.")


def resolve_specific_version_url(os_name, version):
    if not _VERSION_PATTERN.fullmatch(version):
        raise RuntimeError(f"[android_adbkit] invalid version '{version}', expected format MAJOR.MINOR.MICRO (for example '35.0.2').")

    for archive_os_name in _resolve_archive_os_names(os_name):
        download_url = _VERSIONED_DOWNLOAD_URL.format(version=version, archive_os=archive_os_name)

        if _url_exists(download_url):
            return download_url


    raise RuntimeError(f"[android_adbkit] version '{version}' was not found in the platform-tools downloads for '{os_name}'.")