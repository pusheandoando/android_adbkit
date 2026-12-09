# android_adbkit/core/install_state.py
import os





_VERSION_FILE_NAME = ".android_adbkit_version"





def _version_file_path(tools_dir):
    return os.path.join(tools_dir, _VERSION_FILE_NAME)


def read_installed_version(tools_dir):
    try:
        with open(_version_file_path(tools_dir), "r", encoding="utf-8") as version_file:
            content = version_file.read().strip()
    except OSError:
        return None

    if not content:
        return None


    return content


def write_installed_version(tools_dir, version):
    version_file_path = _version_file_path(tools_dir)
    temp_path = f"{version_file_path}.tmp"

    with open(temp_path, "w", encoding="utf-8") as version_file:
        version_file.write(version)

    os.replace(temp_path, version_file_path)