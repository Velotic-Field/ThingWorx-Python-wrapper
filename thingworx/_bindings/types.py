"""
ctypes Structure definitions for ThingWorx C SDK types.

Structs that are only accessed through SDK functions use opaque (c_void_p) pointers.
Structs whose fields are directly accessed from Python are fully defined.
"""

import ctypes

# ============================================================================
# Platform-specific type aliases
# ============================================================================
DATETIME = ctypes.c_uint64          # uint64_t milliseconds since epoch
TW_MUTEX = ctypes.c_void_p         # pthread_mutex_t* (Linux) / HANDLE (Windows)
TW_FILE_HANDLE = ctypes.c_void_p   # FILE* (Linux) / HANDLE (Windows)

# ============================================================================
# Forward declarations (opaque pointers for types we don't need to inspect)
# ============================================================================
twWs_p = ctypes.c_void_p           # twWs*
twMessageHandler_p = ctypes.c_void_p  # twMessageHandler*
cJSON_p = ctypes.c_void_p          # cJSON*


# ============================================================================
# twStream
# ============================================================================
class twStream(ctypes.Structure):
    _fields_ = [
        ("data", ctypes.c_char_p),
        ("ptr", ctypes.c_char_p),
        ("length", ctypes.c_uint32),
        ("maxlength", ctypes.c_uint32),
        ("ownsData", ctypes.c_char),
        ("file", TW_FILE_HANDLE),
    ]


# ============================================================================
# twLocation
# ============================================================================
class twLocation(ctypes.Structure):
    _fields_ = [
        ("latitude", ctypes.c_double),
        ("longitude", ctypes.c_double),
        ("elevation", ctypes.c_double),
    ]


# ============================================================================
# twPrimitive -- with union for val
# ============================================================================
class _twPrimitive_bytes(ctypes.Structure):
    _fields_ = [
        ("data", ctypes.c_char_p),
        ("len", ctypes.c_int32),
    ]


class _twPrimitive_val(ctypes.Union):
    _fields_ = [
        ("integer", ctypes.c_int32),
        ("long64", ctypes.c_int64),
        ("number", ctypes.c_double),
        ("datetime", DATETIME),
        ("location", twLocation),
        ("boolean", ctypes.c_char),
        ("bytes", _twPrimitive_bytes),
        ("infotable", ctypes.c_void_p),  # twInfoTable*
        ("variant", ctypes.c_void_p),    # twPrimitive*
    ]


class twPrimitive(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_int),        # enum BaseType
        ("typeFamily", ctypes.c_int),   # enum BaseType
        ("length", ctypes.c_uint32),
        ("val", _twPrimitive_val),
    ]


# ============================================================================
# twList / ListEntry
# ============================================================================
class ListEntry(ctypes.Structure):
    pass

ListEntry._fields_ = [
    ("next", ctypes.POINTER(ListEntry)),
    ("prev", ctypes.POINTER(ListEntry)),
    ("value", ctypes.c_void_p),
]


class twList(ctypes.Structure):
    _fields_ = [
        ("count", ctypes.c_int),
        ("first", ctypes.POINTER(ListEntry)),
        ("last", ctypes.POINTER(ListEntry)),
        ("mtx", TW_MUTEX),
        ("delete_function", ctypes.c_void_p),   # del_func
        ("parse_function", ctypes.c_void_p),     # parse_func
    ]


# ============================================================================
# DataShape types
# ============================================================================
class twDataShapeAspect(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("value", ctypes.POINTER(twPrimitive)),
    ]


class twDataShapeEntry(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("description", ctypes.c_char_p),
        ("type", ctypes.c_int),  # enum BaseType
        ("aspects", ctypes.POINTER(twList)),
    ]


class twDataShape(ctypes.Structure):
    _fields_ = [
        ("numEntries", ctypes.c_int),
        ("entries", ctypes.POINTER(twList)),
        ("name", ctypes.c_char_p),
    ]


# ============================================================================
# twInfoTableRow / twInfoTable
# ============================================================================
class twInfoTableRow(ctypes.Structure):
    _fields_ = [
        ("numFields", ctypes.c_uint16),
        ("fieldEntries", ctypes.POINTER(twList)),
    ]


class twInfoTable(ctypes.Structure):
    _fields_ = [
        ("ds", ctypes.POINTER(twDataShape)),
        ("rows", ctypes.POINTER(twList)),
        ("length", ctypes.c_uint32),
        ("mtx", TW_MUTEX),
    ]


# ============================================================================
# twMessage (partial -- used as opaque for most operations)
# We define just enough fields for the genericRequest_cb callback
# ============================================================================
class twMessage(ctypes.Structure):
    """Partial definition -- most fields accessed via SDK functions."""
    _fields_ = [
        ("version", ctypes.c_uint8),
        ("code", ctypes.c_uint8),       # enum msgCodeEnum
        ("requestId", ctypes.c_uint32),
        ("endpointId", ctypes.c_uint32),
        ("sessionId", ctypes.c_uint32),
        ("multipartMarker", ctypes.c_char),
        ("length", ctypes.c_uint32),
        ("type", ctypes.c_uint8),       # enum msgType
        ("body", ctypes.c_void_p),      # union of request/response body
    ]


# ============================================================================
# callbackInfo / bindListEntry (API internal structs)
# ============================================================================
class callbackInfo(ctypes.Structure):
    _fields_ = [
        ("entityType", ctypes.c_int),           # enum entityTypeEnum
        ("entityName", ctypes.c_char_p),
        ("characteristicType", ctypes.c_int),   # enum characteristicEnum
        ("characteristicName", ctypes.c_char_p),
        ("characteristicDefinition", ctypes.c_void_p),
        ("cb", ctypes.c_void_p),
        ("userdata", ctypes.c_void_p),
    ]


class bindListEntry(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("needsPropertyUpdate", ctypes.c_char),
    ]


# ============================================================================
# File Transfer types
# ============================================================================
class twFileTransferInfo(ctypes.Structure):
    """Mirror of ``twFileTransferInfo`` in the C SDK's twFileManager.h. Field
    order/types must match exactly -- it's read directly in the file-transfer
    callback. (Verified against src/fileTransfer/twFileManager.h.)"""
    _fields_ = [
        ("sourceRepository", ctypes.c_char_p),
        ("sourcePath", ctypes.c_char_p),
        ("sourceFile", ctypes.c_char_p),
        ("sourceChecksum", ctypes.c_char_p),
        ("targetRepository", ctypes.c_char_p),
        ("targetPath", ctypes.c_char_p),
        ("targetFile", ctypes.c_char_p),
        ("targetChecksum", ctypes.c_char_p),
        ("startTime", DATETIME),
        ("endTime", DATETIME),
        ("duration", ctypes.c_int32),
        ("state", ctypes.c_char_p),
        ("isComplete", ctypes.c_char),
        ("size", ctypes.c_double),
        ("transferId", ctypes.c_char_p),
        ("user", ctypes.c_char_p),
        ("message", ctypes.c_char_p),
    ]


# ============================================================================
# Subscribed property types
# ============================================================================
class twSubscribedProperty(ctypes.Structure):
    _fields_ = [
        ("entity", ctypes.c_char_p),
        ("prop", ctypes.c_void_p),  # twProperty*
        ("fold", ctypes.c_char),
        ("foldedPropertyNeedsUpdate", ctypes.c_char),
        ("size", ctypes.c_uint32),
    ]


# ============================================================================
# twApi struct (the singleton -- usually accessed as opaque pointer)
# ============================================================================
class twApi(ctypes.Structure):
    """Partial definition of the API singleton. Accessed via twApi_GetApi()."""
    _fields_ = [
        ("mh", twMessageHandler_p),
        ("callbackList", ctypes.c_void_p),  # twDict*
        ("boundList", ctypes.c_void_p),     # twDict*
        ("bindEventCallbackList", ctypes.c_void_p),  # twList*
        ("synchronizeStateEventCallbackList", ctypes.c_void_p),  # twList*
        # ... many more fields, but we access them through API functions
    ]


# ============================================================================
# Convenience pointer types used throughout bindings
# ============================================================================
twStream_p = ctypes.POINTER(twStream)
twPrimitive_p = ctypes.POINTER(twPrimitive)
twPrimitive_pp = ctypes.POINTER(twPrimitive_p)
twLocation_p = ctypes.POINTER(twLocation)
twList_p = ctypes.POINTER(twList)
ListEntry_p = ctypes.POINTER(ListEntry)
twDataShapeAspect_p = ctypes.POINTER(twDataShapeAspect)
twDataShapeEntry_p = ctypes.POINTER(twDataShapeEntry)
twDataShape_p = ctypes.POINTER(twDataShape)
twInfoTableRow_p = ctypes.POINTER(twInfoTableRow)
twInfoTable_p = ctypes.POINTER(twInfoTable)
twInfoTable_pp = ctypes.POINTER(twInfoTable_p)
twMessage_p = ctypes.POINTER(twMessage)
twApi_p = ctypes.POINTER(twApi)
twFileTransferInfo_p = ctypes.POINTER(twFileTransferInfo)
