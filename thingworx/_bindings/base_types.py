"""
Low-level ctypes bindings for twStream and twPrimitive functions.

All functions from twBaseTypes.h.
"""

import ctypes
from thingworx._bindings.types import (
    twStream, twStream_p, twPrimitive, twPrimitive_p,
    twLocation, twLocation_p, twInfoTable_p,
    DATETIME, cJSON_p,
)


def bind(lib):
    """Bind all twStream_* and twPrimitive_* functions to the loaded library."""

    # ========================================================================
    # twStream functions
    # ========================================================================

    # twStream* twStream_Create()
    lib.twStream_Create.argtypes = []
    lib.twStream_Create.restype = twStream_p

    # twStream* twStream_CreateFromCharArray(const char* data, uint32_t length)
    lib.twStream_CreateFromCharArray.argtypes = [ctypes.c_char_p, ctypes.c_uint32]
    lib.twStream_CreateFromCharArray.restype = twStream_p

    # twStream* twStream_CreateFromCharArrayZeroCopy(const char* data, uint32_t length)
    lib.twStream_CreateFromCharArrayZeroCopy.argtypes = [ctypes.c_char_p, ctypes.c_uint32]
    lib.twStream_CreateFromCharArrayZeroCopy.restype = twStream_p

    # void twStream_Delete(void* s)
    lib.twStream_Delete.argtypes = [ctypes.c_void_p]
    lib.twStream_Delete.restype = None

    # char* twStream_GetData(twStream* s)
    lib.twStream_GetData.argtypes = [twStream_p]
    lib.twStream_GetData.restype = ctypes.c_char_p

    # int32_t twStream_GetIndex(twStream* s)
    lib.twStream_GetIndex.argtypes = [twStream_p]
    lib.twStream_GetIndex.restype = ctypes.c_int32

    # int32_t twStream_GetLength(twStream* s)
    lib.twStream_GetLength.argtypes = [twStream_p]
    lib.twStream_GetLength.restype = ctypes.c_int32

    # int twStream_AddBytes(twStream* s, void* b, uint32_t count)
    lib.twStream_AddBytes.argtypes = [twStream_p, ctypes.c_void_p, ctypes.c_uint32]
    lib.twStream_AddBytes.restype = ctypes.c_int

    # int twStream_GetBytes(twStream* s, void* buf, uint32_t count)
    lib.twStream_GetBytes.argtypes = [twStream_p, ctypes.c_void_p, ctypes.c_uint32]
    lib.twStream_GetBytes.restype = ctypes.c_int

    # void twStream_Reset(twStream* s)
    lib.twStream_Reset.argtypes = [twStream_p]
    lib.twStream_Reset.restype = None

    # ========================================================================
    # Helper functions
    # ========================================================================

    # void swap2bytes(char* bytes)
    lib.swap2bytes.argtypes = [ctypes.c_char_p]
    lib.swap2bytes.restype = None

    # void swap4bytes(char* bytes)
    lib.swap4bytes.argtypes = [ctypes.c_char_p]
    lib.swap4bytes.restype = None

    # void swap8bytes(char* bytes)
    lib.swap8bytes.argtypes = [ctypes.c_char_p]
    lib.swap8bytes.restype = None

    # int stringToStream(char* string, twStream* s)
    lib.stringToStream.argtypes = [ctypes.c_char_p, twStream_p]
    lib.stringToStream.restype = ctypes.c_int

    # char* streamToString(twStream* s)
    lib.streamToString.argtypes = [twStream_p]
    lib.streamToString.restype = ctypes.c_char_p

    # enum BaseType baseTypeFromString(const char* s)
    lib.baseTypeFromString.argtypes = [ctypes.c_char_p]
    lib.baseTypeFromString.restype = ctypes.c_int

    # const char* baseTypeToString(enum BaseType b)
    lib.baseTypeToString.argtypes = [ctypes.c_int]
    lib.baseTypeToString.restype = ctypes.c_char_p

    # ========================================================================
    # twPrimitive functions
    # ========================================================================

    # twPrimitive* twPrimitive_Create()
    lib.twPrimitive_Create.argtypes = []
    lib.twPrimitive_Create.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromStream(twStream* s)
    lib.twPrimitive_CreateFromStream.argtypes = [twStream_p]
    lib.twPrimitive_CreateFromStream.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromStreamTyped(twStream* s, enum BaseType type)
    lib.twPrimitive_CreateFromStreamTyped.argtypes = [twStream_p, ctypes.c_int]
    lib.twPrimitive_CreateFromStreamTyped.restype = twPrimitive_p

    # twPrimitive* twPrimitive_ZeroCopy(twPrimitive* p)
    lib.twPrimitive_ZeroCopy.argtypes = [twPrimitive_p]
    lib.twPrimitive_ZeroCopy.restype = twPrimitive_p

    # twPrimitive* twPrimitive_FullCopy(twPrimitive* p)
    lib.twPrimitive_FullCopy.argtypes = [twPrimitive_p]
    lib.twPrimitive_FullCopy.restype = twPrimitive_p

    # void twPrimitive_Delete(void* p)
    lib.twPrimitive_Delete.argtypes = [ctypes.c_void_p]
    lib.twPrimitive_Delete.restype = None

    # int twPrimitive_ToStream(twPrimitive* p, twStream* s)
    lib.twPrimitive_ToStream.argtypes = [twPrimitive_p, twStream_p]
    lib.twPrimitive_ToStream.restype = ctypes.c_int

    # char* twPrimitive_DecoupleStringAndDelete(twPrimitive* p)
    lib.twPrimitive_DecoupleStringAndDelete.argtypes = [twPrimitive_p]
    lib.twPrimitive_DecoupleStringAndDelete.restype = ctypes.c_char_p

    # int twPrimitive_Compare(twPrimitive* p1, twPrimitive* p2)
    lib.twPrimitive_Compare.argtypes = [twPrimitive_p, twPrimitive_p]
    lib.twPrimitive_Compare.restype = ctypes.c_int

    # char twPrimitive_IsTrue(twPrimitive* p1)
    lib.twPrimitive_IsTrue.argtypes = [twPrimitive_p]
    lib.twPrimitive_IsTrue.restype = ctypes.c_char

    # --- CreateFrom* family ---

    # twPrimitive* twPrimitive_CreateFromLocation(const twLocation* value)
    lib.twPrimitive_CreateFromLocation.argtypes = [twLocation_p]
    lib.twPrimitive_CreateFromLocation.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromLocationAndDelete(const twLocation* value)
    lib.twPrimitive_CreateFromLocationAndDelete.argtypes = [twLocation_p]
    lib.twPrimitive_CreateFromLocationAndDelete.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromNumber(double value)
    lib.twPrimitive_CreateFromNumber.argtypes = [ctypes.c_double]
    lib.twPrimitive_CreateFromNumber.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromInteger(int32_t value)
    lib.twPrimitive_CreateFromInteger.argtypes = [ctypes.c_int32]
    lib.twPrimitive_CreateFromInteger.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromLong(int64_t value)
    lib.twPrimitive_CreateFromLong.argtypes = [ctypes.c_int64]
    lib.twPrimitive_CreateFromLong.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromDatetime(DATETIME value)
    lib.twPrimitive_CreateFromDatetime.argtypes = [DATETIME]
    lib.twPrimitive_CreateFromDatetime.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromCurrentTime()
    lib.twPrimitive_CreateFromCurrentTime.argtypes = []
    lib.twPrimitive_CreateFromCurrentTime.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromBoolean(char value)
    lib.twPrimitive_CreateFromBoolean.argtypes = [ctypes.c_char]
    lib.twPrimitive_CreateFromBoolean.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromInfoTable(twInfoTable* it)
    lib.twPrimitive_CreateFromInfoTable.argtypes = [twInfoTable_p]
    lib.twPrimitive_CreateFromInfoTable.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateVariant(twPrimitive* input)
    lib.twPrimitive_CreateVariant.argtypes = [twPrimitive_p]
    lib.twPrimitive_CreateVariant.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromString(const char* value, char duplicate)
    lib.twPrimitive_CreateFromString.argtypes = [ctypes.c_char_p, ctypes.c_char]
    lib.twPrimitive_CreateFromString.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromBlob(const char* value, int32_t length, char isImage, char duplicate)
    lib.twPrimitive_CreateFromBlob.argtypes = [
        ctypes.c_char_p, ctypes.c_int32, ctypes.c_char, ctypes.c_char
    ]
    lib.twPrimitive_CreateFromBlob.restype = twPrimitive_p

    # twPrimitive* twPrimitive_CreateFromVariable(const void* value, enum BaseType type,
    #     char duplicateCharArray, uint32_t blobLength)
    lib.twPrimitive_CreateFromVariable.argtypes = [
        ctypes.c_void_p, ctypes.c_int, ctypes.c_char, ctypes.c_uint32
    ]
    lib.twPrimitive_CreateFromVariable.restype = twPrimitive_p

    # --- JSON ---

    # cJSON* twPrimitive_ToJson(const char* name, twPrimitive* p, cJSON* parent)
    lib.twPrimitive_ToJson.argtypes = [ctypes.c_char_p, twPrimitive_p, cJSON_p]
    lib.twPrimitive_ToJson.restype = cJSON_p

    # twPrimitive* twPrimitive_CreateFromJson(cJSON* j, char* name, enum BaseType type)
    lib.twPrimitive_CreateFromJson.argtypes = [cJSON_p, ctypes.c_char_p, ctypes.c_int]
    lib.twPrimitive_CreateFromJson.restype = twPrimitive_p
