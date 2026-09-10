"""
Low-level ctypes bindings for twExt_* (shapes), twFileManager_*, twTunnelManager_*, and twWs_*.

Functions from twShapes.h, twFileManager.h, twTunnelManager.h, and twWebsocket.h.
"""

import ctypes
from thingworx._bindings.types import (
    twDataShape_p, twInfoTable_p, twFileTransferInfo_p, DATETIME,
)
from thingworx._bindings.callbacks import (
    shapeHandlerFunction, templateHandlerFunction, service_cb,
    twPasswdCallbackFunction, file_cb, tunnel_cb,
    ws_cb, ws_data_cb, ws_binary_data_cb,
)


def bind_shapes(lib):
    """Bind twExt_* shape/template functions from twShapes.h."""

    # void* twExt_LoadExtensionLibrary(char* shapeLibraryName)
    lib.twExt_LoadExtensionLibrary.argtypes = [ctypes.c_char_p]
    lib.twExt_LoadExtensionLibrary.restype = ctypes.c_void_p

    # int twExt_UnloadExtensionLibrary(char* shapeLibraryName)
    lib.twExt_UnloadExtensionLibrary.argtypes = [ctypes.c_char_p]
    lib.twExt_UnloadExtensionLibrary.restype = ctypes.c_int

    # char twExt_DoesThingImplementShape(char* entityName, char* shapeName)
    lib.twExt_DoesThingImplementShape.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twExt_DoesThingImplementShape.restype = ctypes.c_char

    # char twExt_DoesThingImplementTemplate(char* entityName, char* templateName)
    lib.twExt_DoesThingImplementTemplate.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twExt_DoesThingImplementTemplate.restype = ctypes.c_char

    # int twExt_AddEdgeThingShape(const char* entityName, const char* shapeName, const char* thing_namespace)
    lib.twExt_AddEdgeThingShape.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p]
    lib.twExt_AddEdgeThingShape.restype = ctypes.c_int

    # void twExt_RegisterShape(const char* shapeName, shapeHandlerFunction shapeConstructorFunction)
    lib.twExt_RegisterShape.argtypes = [ctypes.c_char_p, shapeHandlerFunction]
    lib.twExt_RegisterShape.restype = None

    # void twExt_RegisterTemplate(const char* templateName, templateHandlerFunction handler)
    lib.twExt_RegisterTemplate.argtypes = [ctypes.c_char_p, templateHandlerFunction]
    lib.twExt_RegisterTemplate.restype = None

    # void twExt_SetThingAsBasedOnTemplateOf(const char* thingName, const char* templateName)
    lib.twExt_SetThingAsBasedOnTemplateOf.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twExt_SetThingAsBasedOnTemplateOf.restype = None

    # void twExt_InheritFromTemplate(const char* thingName, const char* templateNameToInherit)
    lib.twExt_InheritFromTemplate.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twExt_InheritFromTemplate.restype = None

    # service_cb twExt_GetCallbackForService(char* entityName, char* serviceName)
    lib.twExt_GetCallbackForService.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twExt_GetCallbackForService.restype = service_cb

    # int twExt_RegisterStandardProperty(const char* entityName, const char* propertyName,
    #     const char* thing_namespace, enum BaseType propertyType,
    #     const char* propertyDescription, char* propertyPushType, double propertyPushThreshold)
    lib.twExt_RegisterStandardProperty.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_double,
    ]
    lib.twExt_RegisterStandardProperty.restype = ctypes.c_int

    # int twExt_RegisterNamespacedService(const char* entityName, const char* serviceName,
    #     const char* thing_namespace, const char* serviceDescription,
    #     twDataShape* inputs, enum BaseType outputType, twDataShape* outputDataShape,
    #     service_cb cb, void* userdata)
    lib.twExt_RegisterNamespacedService.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        twDataShape_p, ctypes.c_int, twDataShape_p,
        service_cb, ctypes.c_void_p,
    ]
    lib.twExt_RegisterNamespacedService.restype = ctypes.c_int

    # Note: twExt_CreateThingFromTemplate is variadic and cannot be called via ctypes.
    # Use twExt_InheritFromTemplate + twExt_AddEdgeThingShape as a workaround.


def bind_file_manager(lib):
    """Bind twFileManager_* functions from twFileManager.h."""

    # int twFileManager_Create()
    lib.twFileManager_Create.argtypes = []
    lib.twFileManager_Create.restype = ctypes.c_int

    # int twFileManager_Delete()
    lib.twFileManager_Delete.argtypes = []
    lib.twFileManager_Delete.restype = ctypes.c_int

    # char twFileManager_IsEnabled()
    lib.twFileManager_IsEnabled.argtypes = []
    lib.twFileManager_IsEnabled.restype = ctypes.c_char

    # int twFileManager_AddVirtualDir(const char* thingName, char* dirName, char* path)
    lib.twFileManager_AddVirtualDir.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p]
    lib.twFileManager_AddVirtualDir.restype = ctypes.c_int

    # int twFileManager_RemoveVirtualDir(const char* thingName, char* dirName)
    lib.twFileManager_RemoveVirtualDir.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twFileManager_RemoveVirtualDir.restype = ctypes.c_int

    # void twFileManager_CloseFile(void* file)
    lib.twFileManager_CloseFile.argtypes = [ctypes.c_void_p]
    lib.twFileManager_CloseFile.restype = None

    # void twFileManager_MakeFileCallback(char rcvd, twFileTransferInfo* fti)
    lib.twFileManager_MakeFileCallback.argtypes = [ctypes.c_char, twFileTransferInfo_p]
    lib.twFileManager_MakeFileCallback.restype = None

    # int twFileManager_RegisterFileCallback(file_cb cb, char* filter, char onceOnly, void* userdata)
    lib.twFileManager_RegisterFileCallback.argtypes = [
        file_cb, ctypes.c_char_p, ctypes.c_char, ctypes.c_void_p,
    ]
    lib.twFileManager_RegisterFileCallback.restype = ctypes.c_int

    # int twFileManager_UnregisterFileCallback(file_cb cb, char* filter, void* userdata)
    lib.twFileManager_UnregisterFileCallback.argtypes = [file_cb, ctypes.c_char_p, ctypes.c_void_p]
    lib.twFileManager_UnregisterFileCallback.restype = ctypes.c_int

    # int twFileManager_SendFile(const char* sourceRepo, const char* sourcePath,
    #     const char* sourceFile, const char* targetRepo, const char* targetPath,
    #     const char* targetFile, uint32_t timeout, char asynch, char** tid)
    # NB: tid is a caller-supplied OUTPUT BUFFER (char*), not char** and not
    # optional. The SDK pre-flight rejects NULL, logs
    # "twFileManager_SendFile: Missing parameters" and returns TW_INVALID_PARAM
    # (101) naming none of the six paths that are actually fine. Declared
    # char** it was worse: ctypes refused the buffer outright with
    #     argument 9: TypeError: expected LP_c_char_p instance
    #                 instead of c_char_Array_256
    # so no upload could ever succeed. Pass ctypes.create_string_buffer(256).
    lib.twFileManager_SendFile.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_uint32, ctypes.c_char, ctypes.c_char_p,
    ]
    lib.twFileManager_SendFile.restype = ctypes.c_int

    # int twFileManager_GetFile(const char* sourceRepo, const char* sourcePath,
    #     const char* sourceFile, const char* targetRepo, const char* targetPath,
    #     const char* targetFile, uint32_t timeout, char asynch, char** tid)
    # NB: tid is a caller-supplied OUTPUT BUFFER (char*), not char** and not
    # optional. The SDK pre-flight rejects NULL, logs
    # "twFileManager_GetFile: Missing parameters" and returns TW_INVALID_PARAM
    # (101) naming none of the six paths that are actually fine. Declared
    # char** it was worse: ctypes refused the buffer outright with
    #     argument 9: TypeError: expected LP_c_char_p instance
    #                 instead of c_char_Array_256
    # so no upload could ever succeed. Pass ctypes.create_string_buffer(256).
    lib.twFileManager_GetFile.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_uint32, ctypes.c_char, ctypes.c_char_p,
    ]
    lib.twFileManager_GetFile.restype = ctypes.c_int

    # void twFileManager_CheckStalledTransfers()
    lib.twFileManager_CheckStalledTransfers.argtypes = []
    lib.twFileManager_CheckStalledTransfers.restype = None


def bind_tunnel_manager(lib):
    """Bind twTunnelManager_* functions from twTunnelManager.h."""

    # int twTunnelManager_Create()
    lib.twTunnelManager_Create.argtypes = []
    lib.twTunnelManager_Create.restype = ctypes.c_int

    # int twTunnelManager_Delete()
    lib.twTunnelManager_Delete.argtypes = []
    lib.twTunnelManager_Delete.restype = ctypes.c_int

    # void twTunnelManager_TaskerFunction(DATETIME now, void* params)
    lib.twTunnelManager_TaskerFunction.argtypes = [DATETIME, ctypes.c_void_p]
    lib.twTunnelManager_TaskerFunction.restype = None

    # void twTunnelManager_ThreadFunction(DATETIME now, void* params)
    lib.twTunnelManager_ThreadFunction.argtypes = [DATETIME, ctypes.c_void_p]
    lib.twTunnelManager_ThreadFunction.restype = None

    # int twTunnelManager_StopAllTunnels()
    lib.twTunnelManager_StopAllTunnels.argtypes = []
    lib.twTunnelManager_StopAllTunnels.restype = ctypes.c_int

    # int twTunnelManager_UpdateTunnelServerInfo(char* host, uint16_t port,
    #     twPasswdCallbackFunction appkeyCallback)
    lib.twTunnelManager_UpdateTunnelServerInfo.argtypes = [
        ctypes.c_char_p, ctypes.c_uint16, twPasswdCallbackFunction,
    ]
    lib.twTunnelManager_UpdateTunnelServerInfo.restype = ctypes.c_int

    # int twTunnelManager_RegisterTunnelCallback(tunnel_cb cb, char* id, void* userdata)
    lib.twTunnelManager_RegisterTunnelCallback.argtypes = [
        tunnel_cb, ctypes.c_char_p, ctypes.c_void_p,
    ]
    lib.twTunnelManager_RegisterTunnelCallback.restype = ctypes.c_int

    # int twTunnelManager_UnregisterTunnelCallback(tunnel_cb cb, char* id, void* userdata)
    lib.twTunnelManager_UnregisterTunnelCallback.argtypes = [
        tunnel_cb, ctypes.c_char_p, ctypes.c_void_p,
    ]
    lib.twTunnelManager_UnregisterTunnelCallback.restype = ctypes.c_int

    # void twTunnelManager_SetProxyInfo(char* proxyHost, uint16_t proxyPort,
    #     char* proxyUser, twPasswdCallbackFunction proxyPassCallback)
    lib.twTunnelManager_SetProxyInfo.argtypes = [
        ctypes.c_char_p, ctypes.c_uint16, ctypes.c_char_p, twPasswdCallbackFunction,
    ]
    lib.twTunnelManager_SetProxyInfo.restype = None

    # void twTunnelManager_SetSelfSignedOk(char state)
    lib.twTunnelManager_SetSelfSignedOk.argtypes = [ctypes.c_char]
    lib.twTunnelManager_SetSelfSignedOk.restype = None

    # void twTunnelManager_DisableCertValidation(char state)
    lib.twTunnelManager_DisableCertValidation.argtypes = [ctypes.c_char]
    lib.twTunnelManager_DisableCertValidation.restype = None

    # void twTunnelManager_DisableEncryption(char state)
    lib.twTunnelManager_DisableEncryption.argtypes = [ctypes.c_char]
    lib.twTunnelManager_DisableEncryption.restype = None

    # void twTunnelManager_SetX509Fields(char* subject_cn, char* subject_o, char* subject_ou,
    #     char* issuer_cn, char* issuer_o, char* issuer_ou)
    lib.twTunnelManager_SetX509Fields.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
    ]
    lib.twTunnelManager_SetX509Fields.restype = None

    # void twTunnelManager_LoadCACert(const char* file, int type)
    lib.twTunnelManager_LoadCACert.argtypes = [ctypes.c_char_p, ctypes.c_int]
    lib.twTunnelManager_LoadCACert.restype = None

    # void twTunnelManager_LoadClientCert(char* file)
    lib.twTunnelManager_LoadClientCert.argtypes = [ctypes.c_char_p]
    lib.twTunnelManager_LoadClientCert.restype = None

    # void twTunnelManager_SetClientKey(const char* file,
    #     twPasswdCallbackFunction passphraseCallback, int type)
    lib.twTunnelManager_SetClientKey.argtypes = [
        ctypes.c_char_p, twPasswdCallbackFunction, ctypes.c_int,
    ]
    lib.twTunnelManager_SetClientKey.restype = None


def bind_websocket(lib):
    """Bind twWs_* functions from twWebsocket.h."""

    # int twWs_Create(char* host, uint16_t port, char* resource,
    #     twPasswdCallbackFunction app_key_function, char* gatewayName,
    #     uint32_t messageChunkSize, uint16_t frameSize)
    lib.twWs_Create.argtypes = [
        ctypes.c_char_p, ctypes.c_uint16, ctypes.c_char_p,
        twPasswdCallbackFunction, ctypes.c_char_p,
        ctypes.c_uint32, ctypes.c_uint16,
    ]
    lib.twWs_Create.restype = ctypes.c_int

    # int twWs_Delete(twWs* ws)
    lib.twWs_Delete.argtypes = [ctypes.c_void_p]
    lib.twWs_Delete.restype = ctypes.c_int

    # int twWs_Connect(twWs* ws, uint32_t timeout)
    lib.twWs_Connect.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    lib.twWs_Connect.restype = ctypes.c_int

    # int twWs_Disconnect(twWs* ws, enum close_status code, char* reason)
    lib.twWs_Disconnect.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p]
    lib.twWs_Disconnect.restype = ctypes.c_int

    # char twWs_IsConnected(twWs* ws)
    lib.twWs_IsConnected.argtypes = [ctypes.c_void_p]
    lib.twWs_IsConnected.restype = ctypes.c_char

    # int twWs_RegisterConnectCallback(twWs* ws, ws_cb cb)
    lib.twWs_RegisterConnectCallback.argtypes = [ctypes.c_void_p, ws_cb]
    lib.twWs_RegisterConnectCallback.restype = ctypes.c_int

    # int twWs_RegisterCloseCallback(twWs* ws, ws_data_cb cb)
    lib.twWs_RegisterCloseCallback.argtypes = [ctypes.c_void_p, ws_data_cb]
    lib.twWs_RegisterCloseCallback.restype = ctypes.c_int

    # int twWs_RegisterBinaryMessageCallback(twWs* ws, ws_binary_data_cb cb)
    lib.twWs_RegisterBinaryMessageCallback.argtypes = [ctypes.c_void_p, ws_binary_data_cb]
    lib.twWs_RegisterBinaryMessageCallback.restype = ctypes.c_int

    # int twWs_RegisterTextMessageCallback(twWs* ws, ws_data_cb cb)
    lib.twWs_RegisterTextMessageCallback.argtypes = [ctypes.c_void_p, ws_data_cb]
    lib.twWs_RegisterTextMessageCallback.restype = ctypes.c_int

    # int twWs_RegisterPingCallback(twWs* ws, ws_data_cb cb)
    lib.twWs_RegisterPingCallback.argtypes = [ctypes.c_void_p, ws_data_cb]
    lib.twWs_RegisterPingCallback.restype = ctypes.c_int

    # int twWs_RegisterPongCallback(twWs* ws, ws_data_cb cb)
    lib.twWs_RegisterPongCallback.argtypes = [ctypes.c_void_p, ws_data_cb]
    lib.twWs_RegisterPongCallback.restype = ctypes.c_int

    # int twWs_Receive(twWs* ws, uint32_t timeout)
    lib.twWs_Receive.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    lib.twWs_Receive.restype = ctypes.c_int

    # int twWs_SendMessage(twWs* ws, char* buf, uint32_t length, char isText)
    lib.twWs_SendMessage.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32, ctypes.c_char]
    lib.twWs_SendMessage.restype = ctypes.c_int

    # int twWs_SendPing(twWs* ws, char* msg)
    lib.twWs_SendPing.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.twWs_SendPing.restype = ctypes.c_int

    # int twWs_SendPong(twWs* ws, char* msg)
    lib.twWs_SendPong.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.twWs_SendPong.restype = ctypes.c_int

    # int twWs_SendDataFrame(twWs* ws, char* msg, uint16_t length,
    #     char isContinuation, char isFinal, char isText)
    lib.twWs_SendDataFrame.argtypes = [
        ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint16,
        ctypes.c_char, ctypes.c_char, ctypes.c_char,
    ]
    lib.twWs_SendDataFrame.restype = ctypes.c_int


def bind_all_extended(lib):
    """Bind all extended module functions. Call after core bindings."""
    bind_shapes(lib)
    bind_file_manager(lib)
    bind_tunnel_manager(lib)
    bind_websocket(lib)
