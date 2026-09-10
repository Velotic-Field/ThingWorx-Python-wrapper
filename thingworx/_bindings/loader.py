"""
Platform-specific loader for the ThingWorx C SDK shared library.

Searches for twCSdk.so (Linux) or twCSdk.dll (Windows) in:
  1. Path specified by TWCSDK_LIB_PATH environment variable
  2. Current working directory
  3. Directory of this Python package
  4. System library paths (LD_LIBRARY_PATH / PATH)
"""

import ctypes
import os
import sys
import platform

_lib = None
_LIB_NAME_LINUX = "libtwCSdk.so"
_LIB_NAME_WINDOWS = "twCSdk.dll"
_LIB_NAME_MACOS = "libtwCSdk.dylib"


def _get_lib_name():
    system = platform.system()
    if system == "Linux":
        return _LIB_NAME_LINUX
    elif system == "Windows":
        return _LIB_NAME_WINDOWS
    elif system == "Darwin":
        return _LIB_NAME_MACOS
    else:
        raise OSError(f"Unsupported platform: {system}")


def _find_library():
    lib_name = _get_lib_name()
    search_paths = []

    # 1. Environment variable
    env_path = os.environ.get("TWCSDK_LIB_PATH")
    if env_path:
        search_paths.append(os.path.join(env_path, lib_name))
        # Also check if env_path is the full path to the library
        if os.path.isfile(env_path):
            search_paths.insert(0, env_path)

    # 2. Current working directory
    search_paths.append(os.path.join(os.getcwd(), lib_name))

    # 3. Directory of this package
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    search_paths.append(os.path.join(pkg_dir, lib_name))
    search_paths.append(os.path.join(pkg_dir, "..", lib_name))
    search_paths.append(os.path.join(pkg_dir, "..", "..", lib_name))

    # Check each candidate
    for path in search_paths:
        if os.path.isfile(path):
            return os.path.abspath(path)

    # 4. Fall back to system search (let ctypes handle it)
    return lib_name


def load_library():
    """Load the ThingWorx C SDK shared library and return the ctypes handle."""
    global _lib
    if _lib is not None:
        return _lib

    lib_path = _find_library()

    try:
        if platform.system() == "Windows":
            _lib = ctypes.WinDLL(lib_path)
        else:
            _lib = ctypes.CDLL(lib_path)
    except OSError as e:
        raise OSError(
            f"Failed to load ThingWorx C SDK library '{lib_path}'. "
            f"Set TWCSDK_LIB_PATH environment variable to the directory "
            f"containing {_get_lib_name()}, or place it in the current "
            f"working directory.\nOriginal error: {e}"
        ) from e

    return _lib


def get_library():
    """Get the loaded library handle, loading it if necessary."""
    global _lib
    if _lib is None:
        return load_library()
    return _lib
