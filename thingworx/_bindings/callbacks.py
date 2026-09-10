"""
ctypes CFUNCTYPE definitions for all ThingWorx C SDK callback types.

These are used both for setting argtypes on C functions that accept callbacks,
and for creating Python callable wrappers that can be passed to the C SDK.

IMPORTANT: Instances of these CFUNCTYPE objects must be kept alive (stored in
a Python variable) for as long as the C SDK might call them. If the Python
object is garbage collected, the callback pointer becomes dangling.
"""

import ctypes
from thingworx._bindings.types import (
    twInfoTable_p, twInfoTable_pp, twMessage_p, twFileTransferInfo_p,
    DATETIME,
)

# ============================================================================
# property_cb
# enum msgCodeEnum (*property_cb)(
#     const char* entityName, const char* propertyName,
#     twInfoTable** value, char isWrite, void* userdata)
# ============================================================================
property_cb = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return: enum msgCodeEnum
    ctypes.c_char_p,       # entityName
    ctypes.c_char_p,       # propertyName
    twInfoTable_pp,        # value (in/out)
    ctypes.c_char,         # isWrite
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# service_cb
# enum msgCodeEnum (*service_cb)(
#     const char* entityName, const char* serviceName,
#     twInfoTable* params, twInfoTable** content, void* userdata)
# ============================================================================
service_cb = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return: enum msgCodeEnum
    ctypes.c_char_p,       # entityName
    ctypes.c_char_p,       # serviceName
    twInfoTable_p,         # params
    twInfoTable_pp,        # content (out)
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# genericRequest_cb
# twMessage* (*genericRequest_cb)(twMessage* msg)
# ============================================================================
genericRequest_cb = ctypes.CFUNCTYPE(
    ctypes.c_void_p,       # return: twMessage* (as void* — POINTER types not supported as restype in CFUNCTYPE)
    ctypes.c_void_p,       # msg (twMessage*)
)

# ============================================================================
# bindEvent_cb
# void (*bindEvent_cb)(char* entityName, char isBound, void* userdata)
# ============================================================================
bindEvent_cb = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_char_p,       # entityName
    ctypes.c_char,         # isBound
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# synchronizeEvent_cb
# void (*synchronizeEvent_cb)(char* entityName, twInfoTable* subscriptionInfo, void* userdata)
# ============================================================================
synchronizeEvent_cb = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_char_p,       # entityName
    twInfoTable_p,         # subscriptionInfo
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# authEvent_cb
# void (*authEvent_cb)(char* credentialType, char* credentialValue, void* userdata)
# ============================================================================
authEvent_cb = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_char_p,       # credentialType
    ctypes.c_char_p,       # credentialValue
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# eventcb (connect/close/ping/pong callback)
# int (*eventcb)(twWs* ws, const char* data, size_t length)
# ============================================================================
eventcb = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return: int
    ctypes.c_void_p,       # ws (twWs*)
    ctypes.c_char_p,       # data
    ctypes.c_size_t,       # length
)

# ============================================================================
# response_cb
# int (*response_cb)(uint32_t id, enum msgCodeEnum code, char* reason, twInfoTable* content)
# ============================================================================
response_cb = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return: int
    ctypes.c_uint32,       # id
    ctypes.c_int,          # code (enum msgCodeEnum)
    ctypes.c_char_p,       # reason
    twInfoTable_p,         # content
)

# ============================================================================
# twPasswdCallbackFunction
# void (*twPasswdCallbackFunction)(char* passwdBuffer, unsigned int maxPasswdSize)
# NOTE: passwdBuffer is a writable char* buffer, NOT a const char*.
# We use POINTER(c_char) so ctypes passes a writable pointer, not an
# immutable Python bytes object (which is what c_char_p would give).
# ============================================================================
twPasswdCallbackFunction = ctypes.CFUNCTYPE(
    None,                               # return: void
    ctypes.POINTER(ctypes.c_char),      # passwdBuffer (writable)
    ctypes.c_uint,                      # maxPasswdSize
)

# ============================================================================
# twTaskFunction
# void (*twTaskFunction)(uint64_t sys_msecs, void* params)
# ============================================================================
twTaskFunction = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_uint64,       # sys_msecs (DATETIME)
    ctypes.c_void_p,       # params
)

# ============================================================================
# file_cb
# void (*file_cb)(char fileRcvd, twFileTransferInfo* info, void* userdata)
# ============================================================================
file_cb = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_char,         # fileRcvd
    twFileTransferInfo_p,  # info
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# tunnel_cb
# void (*tunnel_cb)(char started, const char* tid, const char* thingName,
#                   const char* peerName, ...)
# Note: The actual signature has more params but ctypes can handle the first 4
# ============================================================================
tunnel_cb = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_char,         # started
    ctypes.c_char_p,       # tid
    ctypes.c_char_p,       # thingName
    ctypes.c_char_p,       # peerName
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# del_func -- list/map item deletion callback
# void (*del_func)(void* item)
# ============================================================================
del_func = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_void_p,       # item
)

# ============================================================================
# parse_func -- list item parse/key function
# const char* (*parse_func)(void* item)
# ============================================================================
parse_func = ctypes.CFUNCTYPE(
    ctypes.c_char_p,       # return: const char*
    ctypes.c_void_p,       # item
)

# ============================================================================
# twForEachHander -- list/map iteration handler
# int (*twForEachHander)(void* key, size_t keySize, void* currentValue, void* userData)
# ============================================================================
twForEachHander = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return: TW_FOREACH_CONTINUE(0) or TW_FOREACH_EXIT(1)
    ctypes.c_void_p,       # key
    ctypes.c_size_t,       # keySize
    ctypes.c_void_p,       # currentValue
    ctypes.c_void_p,       # userData
)

# ============================================================================
# init_cb_t
# void (*init_cb_t)(void* userdata)
# ============================================================================
init_cb_t = ctypes.CFUNCTYPE(
    None,                  # return: void
    ctypes.c_void_p,       # userdata
)

# ============================================================================
# WebSocket specific callbacks
# ============================================================================
# ws_cb: void callback with no data args
ws_cb = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return
    ctypes.c_void_p,       # ws
)

# ws_data_cb: callback with data and length
ws_data_cb = ctypes.CFUNCTYPE(
    ctypes.c_int,          # return
    ctypes.c_void_p,       # ws
    ctypes.c_char_p,       # data
    ctypes.c_size_t,       # length
)

# ws_binary_data_cb: same as ws_data_cb for binary messages
ws_binary_data_cb = ws_data_cb

# Shape/template handler functions
shapeHandlerFunction = ctypes.CFUNCTYPE(
    None,
    ctypes.c_char_p,       # thingName
    ctypes.c_char_p,       # shapeName/namespace
)

templateHandlerFunction = ctypes.CFUNCTYPE(
    None,
    ctypes.c_char_p,       # thingName
    ctypes.c_char_p,       # templateName
)

# LOGGING_FUNCTION
logging_function = ctypes.CFUNCTYPE(
    None,
    ctypes.c_int,          # level (enum LogLevel)
    ctypes.c_char_p,       # timestamp
    ctypes.c_char_p,       # message
)
