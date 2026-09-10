"""
Low-level ctypes bindings for twList, twMap, and twDict functions.

Functions from twList.h, twMap.h, and twDict.h.
"""

import ctypes
from thingworx._bindings.types import (
    twList_p, ListEntry_p, DATETIME,
)
from thingworx._bindings.callbacks import del_func, parse_func, twForEachHander


def bind(lib):
    """Bind all twList_*, twMap_*, and twDict_* functions."""

    # ========================================================================
    # twList functions
    # ========================================================================

    # int twList_Cleanup()
    lib.twList_Cleanup.argtypes = []
    lib.twList_Cleanup.restype = ctypes.c_int

    # twList* twList_Create(del_func delete_function)
    # del_func may be NULL; use c_void_p so that both None and a CFUNCTYPE are accepted.
    lib.twList_Create.argtypes = [ctypes.c_void_p]
    lib.twList_Create.restype = twList_p

    # twList* twList_CreateSearchable(del_func delete_function, parse_func parse_function)
    lib.twList_CreateSearchable.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.twList_CreateSearchable.restype = twList_p

    # twList* twList_Copy(twList* sourceList)
    lib.twList_Copy.argtypes = [twList_p]
    lib.twList_Copy.restype = twList_p

    # int twList_Delete(twList* list)
    lib.twList_Delete.argtypes = [twList_p]
    lib.twList_Delete.restype = ctypes.c_int

    # int twList_DeleteWithoutDeletingContents(twList* list)
    lib.twList_DeleteWithoutDeletingContents.argtypes = [twList_p]
    lib.twList_DeleteWithoutDeletingContents.restype = ctypes.c_int

    # int twList_Clear(twList* list)
    lib.twList_Clear.argtypes = [twList_p]
    lib.twList_Clear.restype = ctypes.c_int

    # int twList_ClearEntries(twList* list)
    lib.twList_ClearEntries.argtypes = [twList_p]
    lib.twList_ClearEntries.restype = ctypes.c_int

    # int twList_Add(twList* list, void* value)
    lib.twList_Add.argtypes = [twList_p, ctypes.c_void_p]
    lib.twList_Add.restype = ctypes.c_int

    # int twList_Remove(twList* list, ListEntry* entry, char deleteValue)
    lib.twList_Remove.argtypes = [twList_p, ListEntry_p, ctypes.c_char]
    lib.twList_Remove.restype = ctypes.c_int

    # ListEntry* twList_Next(twList* list, ListEntry* entry)
    lib.twList_Next.argtypes = [twList_p, ListEntry_p]
    lib.twList_Next.restype = ListEntry_p

    # int twList_Foreach(twList* list, twForEachHander listHandler, void* userData)
    lib.twList_Foreach.argtypes = [twList_p, twForEachHander, ctypes.c_void_p]
    lib.twList_Foreach.restype = ctypes.c_int

    # ListEntry* twList_GetByIndex(twList* list, int index)
    lib.twList_GetByIndex.argtypes = [twList_p, ctypes.c_int]
    lib.twList_GetByIndex.restype = ListEntry_p

    # int twList_GetCount(twList* list)
    lib.twList_GetCount.argtypes = [twList_p]
    lib.twList_GetCount.restype = ctypes.c_int

    # int twList_ReplaceValue(twList* list, ListEntry* entry, void* new_value, char dispose)
    lib.twList_ReplaceValue.argtypes = [twList_p, ListEntry_p, ctypes.c_void_p, ctypes.c_char]
    lib.twList_ReplaceValue.restype = ctypes.c_int

    # int twList_Find(twList* list, void* query, void** result)
    lib.twList_Find.argtypes = [twList_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    lib.twList_Find.restype = ctypes.c_int

    # ========================================================================
    # twMap functions (same API pattern as twList for the most part)
    # twMap is typedef'd from cfuhash internally, but exposed with twMap_ prefix
    # ========================================================================

    try:
        # twMap* twMap_Create(del_func delete_function)
        lib.twMap_Create.argtypes = [ctypes.c_void_p]
        lib.twMap_Create.restype = ctypes.c_void_p  # twMap*

        # int twMap_Delete(twMap* map)
        lib.twMap_Delete.argtypes = [ctypes.c_void_p]
        lib.twMap_Delete.restype = ctypes.c_int

        # int twMap_Add(twMap* map, void* value)
        lib.twMap_Add.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        lib.twMap_Add.restype = ctypes.c_int

        # int twMap_Remove(twMap* map, void* item, char deleteValue)
        lib.twMap_Remove.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char]
        lib.twMap_Remove.restype = ctypes.c_int

        # int twMap_Find(twMap* map, void* query, void** result)
        lib.twMap_Find.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
        lib.twMap_Find.restype = ctypes.c_int

        # int twMap_Clear(twMap* map)
        lib.twMap_Clear.argtypes = [ctypes.c_void_p]
        lib.twMap_Clear.restype = ctypes.c_int

        # int twMap_Foreach(twMap* map, twForEachHander handler, void* userData)
        lib.twMap_Foreach.argtypes = [ctypes.c_void_p, twForEachHander, ctypes.c_void_p]
        lib.twMap_Foreach.restype = ctypes.c_int

        # int twMap_GetCount(twMap* map)
        lib.twMap_GetCount.argtypes = [ctypes.c_void_p]
        lib.twMap_GetCount.restype = ctypes.c_int

        # int twMap_ReplaceValue(twMap* map, void* query, void* new_value, char dispose)
        lib.twMap_ReplaceValue.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char
        ]
        lib.twMap_ReplaceValue.restype = ctypes.c_int
    except AttributeError:
        pass  # twMap may not be exposed in all SDK builds

    # ========================================================================
    # twDict functions
    # ========================================================================

    try:
        # twDict* twDict_Create(del_func delete_function)
        lib.twDict_Create.argtypes = [ctypes.c_void_p]
        lib.twDict_Create.restype = ctypes.c_void_p  # twDict*

        # int twDict_Delete(twDict* dict)
        lib.twDict_Delete.argtypes = [ctypes.c_void_p]
        lib.twDict_Delete.restype = ctypes.c_int

        # int twDict_Add(twDict* dict, void* value)
        lib.twDict_Add.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        lib.twDict_Add.restype = ctypes.c_int

        # int twDict_Remove(twDict* dict, void* item, char deleteValue)
        lib.twDict_Remove.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char]
        lib.twDict_Remove.restype = ctypes.c_int

        # int twDict_Find(twDict* dict, void* query, void** result)
        lib.twDict_Find.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
        lib.twDict_Find.restype = ctypes.c_int

        # int twDict_Clear(twDict* dict)
        lib.twDict_Clear.argtypes = [ctypes.c_void_p]
        lib.twDict_Clear.restype = ctypes.c_int

        # int twDict_Foreach(twDict* dict, twForEachHander handler, void* userData)
        lib.twDict_Foreach.argtypes = [ctypes.c_void_p, twForEachHander, ctypes.c_void_p]
        lib.twDict_Foreach.restype = ctypes.c_int

        # int twDict_GetCount(twDict* dict)
        lib.twDict_GetCount.argtypes = [ctypes.c_void_p]
        lib.twDict_GetCount.restype = ctypes.c_int
    except AttributeError:
        pass  # twDict may not be exposed in all SDK builds
