"""
ThingWorx C SDK low-level bindings package.

Usage:
    from thingworx._bindings import lib

    # lib is the loaded ctypes library with all function signatures bound.
    # All functions match their C SDK counterparts exactly.
"""

from thingworx._bindings.loader import load_library
from thingworx._bindings import base_types as _base_types
from thingworx._bindings import infotable as _infotable
from thingworx._bindings import list as _list
from thingworx._bindings import api as _api
from thingworx._bindings import extended as _extended

_initialized = False
lib = None


def initialize():
    """Load the SDK library and bind all function signatures.

    This is called automatically on first import, but can be called
    explicitly to control initialization timing or handle errors.
    """
    global lib, _initialized
    if _initialized:
        return lib

    lib = load_library()

    # Bind all function signatures in dependency order
    _base_types.bind(lib)
    _infotable.bind(lib)
    _list.bind(lib)
    _api.bind(lib)

    # Extended modules -- wrapped in try/except since not all SDK builds include them
    try:
        _extended.bind_all_extended(lib)
    except (AttributeError, OSError):
        pass  # Some functions may not exist in all SDK builds

    _initialized = True
    return lib


def is_initialized():
    """Check if the bindings have been initialized."""
    return _initialized
