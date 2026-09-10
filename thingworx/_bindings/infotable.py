"""
Low-level ctypes bindings for twDataShape*, twInfoTableRow*, and twInfoTable* functions.

All functions from twInfoTable.h.
"""

import ctypes
from thingworx._bindings.types import (
    twStream_p, twPrimitive_p,
    twDataShapeAspect_p, twDataShapeEntry_p, twDataShape_p,
    twInfoTableRow_p, twInfoTable_p, twInfoTable_pp,
    twLocation, DATETIME, cJSON_p,
)


def bind(lib):
    """Bind all DataShape, InfoTableRow, and InfoTable functions."""

    # ========================================================================
    # twDataShapeAspect
    # ========================================================================

    # twDataShapeAspect* twDataShapeAspect_Create(const char* name, twPrimitive* value)
    lib.twDataShapeAspect_Create.argtypes = [ctypes.c_char_p, twPrimitive_p]
    lib.twDataShapeAspect_Create.restype = twDataShapeAspect_p

    # twDataShapeAspect* twDataShapeAspect_CreateFromStream(twStream* s)
    lib.twDataShapeAspect_CreateFromStream.argtypes = [twStream_p]
    lib.twDataShapeAspect_CreateFromStream.restype = twDataShapeAspect_p

    # void twDataShapeAspect_Delete(void* aspect)
    lib.twDataShapeAspect_Delete.argtypes = [ctypes.c_void_p]
    lib.twDataShapeAspect_Delete.restype = None

    # ========================================================================
    # twDataShapeEntry
    # ========================================================================

    # twDataShapeEntry* twDataShapeEntry_Create(const char* name, const char* description, enum BaseType type)
    lib.twDataShapeEntry_Create.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]
    lib.twDataShapeEntry_Create.restype = twDataShapeEntry_p

    # twDataShapeEntry* twDataShapeEntry_CreateFromStream(twStream* s)
    lib.twDataShapeEntry_CreateFromStream.argtypes = [twStream_p]
    lib.twDataShapeEntry_CreateFromStream.restype = twDataShapeEntry_p

    # void twDataShapeEntry_Delete(void* entry)
    lib.twDataShapeEntry_Delete.argtypes = [ctypes.c_void_p]
    lib.twDataShapeEntry_Delete.restype = None

    # int twDataShapeEntry_AddAspect(twDataShapeEntry* entry, const char* name, twPrimitive* value)
    lib.twDataShapeEntry_AddAspect.argtypes = [twDataShapeEntry_p, ctypes.c_char_p, twPrimitive_p]
    lib.twDataShapeEntry_AddAspect.restype = ctypes.c_int

    # uint32_t twDataShapeEntry_GetLength(twDataShapeEntry* entry)
    lib.twDataShapeEntry_GetLength.argtypes = [twDataShapeEntry_p]
    lib.twDataShapeEntry_GetLength.restype = ctypes.c_uint32

    # int twDataShapeEntry_ToStream(twDataShapeEntry* entry, twStream* s)
    lib.twDataShapeEntry_ToStream.argtypes = [twDataShapeEntry_p, twStream_p]
    lib.twDataShapeEntry_ToStream.restype = ctypes.c_int

    # ========================================================================
    # twDataShape
    # ========================================================================

    # twDataShape* twDataShape_Create(twDataShapeEntry* firstEntry)
    lib.twDataShape_Create.argtypes = [twDataShapeEntry_p]
    lib.twDataShape_Create.restype = twDataShape_p

    # twDataShape* twDataShape_CreateFromStream(twStream* s)
    lib.twDataShape_CreateFromStream.argtypes = [twStream_p]
    lib.twDataShape_CreateFromStream.restype = twDataShape_p

    # void twDataShape_Delete(void* ds)
    lib.twDataShape_Delete.argtypes = [ctypes.c_void_p]
    lib.twDataShape_Delete.restype = None

    # int twDataShape_ToStream(twDataShape* ds, twStream* s)
    lib.twDataShape_ToStream.argtypes = [twDataShape_p, twStream_p]
    lib.twDataShape_ToStream.restype = ctypes.c_int

    # int twDataShape_SetName(twDataShape* ds, char* name)
    lib.twDataShape_SetName.argtypes = [twDataShape_p, ctypes.c_char_p]
    lib.twDataShape_SetName.restype = ctypes.c_int

    # int twDataShape_AddEntry(twDataShape* ds, twDataShapeEntry* entry)
    lib.twDataShape_AddEntry.argtypes = [twDataShape_p, twDataShapeEntry_p]
    lib.twDataShape_AddEntry.restype = ctypes.c_int

    # int twDataShape_GetEntryIndex(twDataShape* ds, const char* name, int* index)
    lib.twDataShape_GetEntryIndex.argtypes = [
        twDataShape_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)
    ]
    lib.twDataShape_GetEntryIndex.restype = ctypes.c_int

    # ========================================================================
    # twInfoTableRow
    # ========================================================================

    # twInfoTableRow* twInfoTableRow_Create(twPrimitive* firstEntry)
    lib.twInfoTableRow_Create.argtypes = [twPrimitive_p]
    lib.twInfoTableRow_Create.restype = twInfoTableRow_p

    # twInfoTableRow* twInfoTableRow_CreateFromStream(twStream* s)
    lib.twInfoTableRow_CreateFromStream.argtypes = [twStream_p]
    lib.twInfoTableRow_CreateFromStream.restype = twInfoTableRow_p

    # void twInfoTableRow_Delete(void* row)
    lib.twInfoTableRow_Delete.argtypes = [ctypes.c_void_p]
    lib.twInfoTableRow_Delete.restype = None

    # int twInfoTableRow_GetCount(twInfoTableRow* row)
    lib.twInfoTableRow_GetCount.argtypes = [twInfoTableRow_p]
    lib.twInfoTableRow_GetCount.restype = ctypes.c_int

    # uint32_t twInfoTableRow_GetLength(twInfoTableRow* row)
    lib.twInfoTableRow_GetLength.argtypes = [twInfoTableRow_p]
    lib.twInfoTableRow_GetLength.restype = ctypes.c_uint32

    # int twInfoTableRow_AddEntry(twInfoTableRow* row, twPrimitive* entry)
    lib.twInfoTableRow_AddEntry.argtypes = [twInfoTableRow_p, twPrimitive_p]
    lib.twInfoTableRow_AddEntry.restype = ctypes.c_int

    # twPrimitive* twInfoTableRow_GetEntry(twInfoTableRow* row, int index)
    lib.twInfoTableRow_GetEntry.argtypes = [twInfoTableRow_p, ctypes.c_int]
    lib.twInfoTableRow_GetEntry.restype = twPrimitive_p

    # int twInfoTableRow_ToStream(twInfoTableRow* row, twStream* s)
    lib.twInfoTableRow_ToStream.argtypes = [twInfoTableRow_p, twStream_p]
    lib.twInfoTableRow_ToStream.restype = ctypes.c_int

    # ========================================================================
    # twInfoTable
    # ========================================================================

    # twInfoTable* twInfoTable_Create(twDataShape* shape)
    lib.twInfoTable_Create.argtypes = [twDataShape_p]
    lib.twInfoTable_Create.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromStream(twStream* s)
    lib.twInfoTable_CreateFromStream.argtypes = [twStream_p]
    lib.twInfoTable_CreateFromStream.restype = twInfoTable_p

    # void twInfoTable_Delete(void* it)
    lib.twInfoTable_Delete.argtypes = [ctypes.c_void_p]
    lib.twInfoTable_Delete.restype = None

    # twInfoTable* twInfoTable_FullCopy(twInfoTable* it)
    lib.twInfoTable_FullCopy.argtypes = [twInfoTable_p]
    lib.twInfoTable_FullCopy.restype = twInfoTable_p

    # twInfoTable* twInfoTable_ZeroCopy(twInfoTable* it)
    lib.twInfoTable_ZeroCopy.argtypes = [twInfoTable_p]
    lib.twInfoTable_ZeroCopy.restype = twInfoTable_p

    # int twInfoTable_Compare(twInfoTable* p1, twInfoTable* p2)
    lib.twInfoTable_Compare.argtypes = [twInfoTable_p, twInfoTable_p]
    lib.twInfoTable_Compare.restype = ctypes.c_int

    # int twInfoTable_AddRow(twInfoTable* it, twInfoTableRow* row)
    lib.twInfoTable_AddRow.argtypes = [twInfoTable_p, twInfoTableRow_p]
    lib.twInfoTable_AddRow.restype = ctypes.c_int

    # twInfoTableRow* twInfoTable_GetEntry(twInfoTable* it, int index)
    lib.twInfoTable_GetEntry.argtypes = [twInfoTable_p, ctypes.c_int]
    lib.twInfoTable_GetEntry.restype = twInfoTableRow_p

    # int twInfoTable_ToStream(twInfoTable* it, twStream* s)
    lib.twInfoTable_ToStream.argtypes = [twInfoTable_p, twStream_p]
    lib.twInfoTable_ToStream.restype = ctypes.c_int

    # --- Convenience creators ---

    # twInfoTable* twInfoTable_CreateFromPrimitive(const char* name, twPrimitive* value)
    lib.twInfoTable_CreateFromPrimitive.argtypes = [ctypes.c_char_p, twPrimitive_p]
    lib.twInfoTable_CreateFromPrimitive.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromString(const char* name, char* value, char duplicate)
    lib.twInfoTable_CreateFromString.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char]
    lib.twInfoTable_CreateFromString.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromNumber(const char* name, double value)
    lib.twInfoTable_CreateFromNumber.argtypes = [ctypes.c_char_p, ctypes.c_double]
    lib.twInfoTable_CreateFromNumber.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromInteger(const char* name, int32_t value)
    lib.twInfoTable_CreateFromInteger.argtypes = [ctypes.c_char_p, ctypes.c_int32]
    lib.twInfoTable_CreateFromInteger.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromLocation(const char* name, twLocation* value)
    lib.twInfoTable_CreateFromLocation.argtypes = [ctypes.c_char_p, ctypes.POINTER(twLocation)]
    lib.twInfoTable_CreateFromLocation.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromBlob(const char* name, char* value, int32_t length, char isImage, char duplicate)
    lib.twInfoTable_CreateFromBlob.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int32, ctypes.c_char, ctypes.c_char
    ]
    lib.twInfoTable_CreateFromBlob.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromDatetime(const char* name, DATETIME value)
    lib.twInfoTable_CreateFromDatetime.argtypes = [ctypes.c_char_p, DATETIME]
    lib.twInfoTable_CreateFromDatetime.restype = twInfoTable_p

    # twInfoTable* twInfoTable_CreateFromBoolean(const char* name, char value)
    lib.twInfoTable_CreateFromBoolean.argtypes = [ctypes.c_char_p, ctypes.c_char]
    lib.twInfoTable_CreateFromBoolean.restype = twInfoTable_p

    # --- Getters ---

    # int twInfoTable_GetString(twInfoTable* it, const char* name, int32_t row, char** value)
    lib.twInfoTable_GetString.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(ctypes.c_char_p)
    ]
    lib.twInfoTable_GetString.restype = ctypes.c_int

    # int twInfoTable_GetNumber(twInfoTable* it, const char* name, int32_t row, double* value)
    lib.twInfoTable_GetNumber.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(ctypes.c_double)
    ]
    lib.twInfoTable_GetNumber.restype = ctypes.c_int

    # int twInfoTable_GetInteger(twInfoTable* it, const char* name, int32_t row, int32_t* value)
    lib.twInfoTable_GetInteger.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(ctypes.c_int32)
    ]
    lib.twInfoTable_GetInteger.restype = ctypes.c_int

    # int twInfoTable_GetLocation(twInfoTable* it, const char* name, int32_t row, twLocation* value)
    lib.twInfoTable_GetLocation.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(twLocation)
    ]
    lib.twInfoTable_GetLocation.restype = ctypes.c_int

    # int twInfoTable_GetBlob(twInfoTable* it, const char* name, int32_t row, char** value, int32_t* length)
    lib.twInfoTable_GetBlob.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32,
        ctypes.POINTER(ctypes.c_char_p), ctypes.POINTER(ctypes.c_int32)
    ]
    lib.twInfoTable_GetBlob.restype = ctypes.c_int

    # int twInfoTable_GetDatetime(twInfoTable* it, const char* name, int32_t row, DATETIME* value)
    lib.twInfoTable_GetDatetime.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(DATETIME)
    ]
    lib.twInfoTable_GetDatetime.restype = ctypes.c_int

    # int twInfoTable_GetBoolean(twInfoTable* it, const char* name, int32_t row, char* value)
    lib.twInfoTable_GetBoolean.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(ctypes.c_char)
    ]
    lib.twInfoTable_GetBoolean.restype = ctypes.c_int

    # int twInfoTable_GetPrimitive(twInfoTable* it, const char* name, int32_t row, twPrimitive** value)
    lib.twInfoTable_GetPrimitive.argtypes = [
        twInfoTable_p, ctypes.c_char_p, ctypes.c_int32,
        ctypes.POINTER(twPrimitive_p)
    ]
    lib.twInfoTable_GetPrimitive.restype = ctypes.c_int

    # --- JSON ---

    # twInfoTable* twInfoTable_CreateFromJson(cJSON* json, char* singleEntryName)
    lib.twInfoTable_CreateFromJson.argtypes = [cJSON_p, ctypes.c_char_p]
    lib.twInfoTable_CreateFromJson.restype = twInfoTable_p
