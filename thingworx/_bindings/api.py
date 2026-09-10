"""
Low-level ctypes bindings for twApi_* functions.

Covers: initialization, connection, TLS, proxy, callbacks,
thing binding, properties, services, events, subscribed properties,
ping, tasker, and offline message store.

Functions from twApi.h, twLogger.h, twTasker.h, and twOSPort.h.
"""

import ctypes
from thingworx._bindings.types import (
    twPrimitive_p, twInfoTable_p, twInfoTable_pp,
    twDataShape_p, twList_p, twApi_p, twMessage_p,
    DATETIME, TW_MUTEX,
)
from thingworx._bindings.callbacks import (
    twPasswdCallbackFunction, eventcb, property_cb, service_cb,
    genericRequest_cb, bindEvent_cb, synchronizeEvent_cb, authEvent_cb,
    response_cb, twTaskFunction, init_cb_t,
)


def bind(lib):
    """Bind all twApi_*, twLogger_*, twTasker_*, and OS port functions."""

    # ========================================================================
    # API Initialization / Deletion
    # ========================================================================

    # int twApi_Initialize(char* host, uint16_t port, char* resource,
    #     twPasswdCallbackFunction app_key_function, char* gatewayName,
    #     uint32_t messageChunkSize, uint16_t frameSize, char autoreconnect)
    lib.twApi_Initialize.argtypes = [
        ctypes.c_char_p, ctypes.c_uint16, ctypes.c_char_p,
        twPasswdCallbackFunction, ctypes.c_char_p,
        ctypes.c_uint32, ctypes.c_uint16, ctypes.c_char,
    ]
    lib.twApi_Initialize.restype = ctypes.c_int

    # int twApi_Delete()
    lib.twApi_Delete.argtypes = []
    lib.twApi_Delete.restype = ctypes.c_int

    # twApi* twApi_GetApi(void)
    lib.twApi_GetApi.argtypes = []
    lib.twApi_GetApi.restype = twApi_p

    # ========================================================================
    # Connection
    # ========================================================================

    # int twApi_Connect(uint32_t timeout, int16_t retries)
    lib.twApi_Connect.argtypes = [ctypes.c_uint32, ctypes.c_int16]
    lib.twApi_Connect.restype = ctypes.c_int

    # int twApi_Disconnect(char* reason)
    lib.twApi_Disconnect.argtypes = [ctypes.c_char_p]
    lib.twApi_Disconnect.restype = ctypes.c_int

    # char twApi_isConnected()
    lib.twApi_isConnected.argtypes = []
    lib.twApi_isConnected.restype = ctypes.c_char

    # char twApi_ConnectionInProgress()
    lib.twApi_ConnectionInProgress.argtypes = []
    lib.twApi_ConnectionInProgress.restype = ctypes.c_char

    # int twApi_StopConnectionAttempt()
    lib.twApi_StopConnectionAttempt.argtypes = []
    lib.twApi_StopConnectionAttempt.restype = ctypes.c_int

    # int twApi_SetDutyCycle(uint8_t duty_cycle, uint32_t period)
    lib.twApi_SetDutyCycle.argtypes = [ctypes.c_uint8, ctypes.c_uint32]
    lib.twApi_SetDutyCycle.restype = ctypes.c_int

    # int twApi_SetPingRate(uint32_t rate)
    lib.twApi_SetPingRate.argtypes = [ctypes.c_uint32]
    lib.twApi_SetPingRate.restype = ctypes.c_int

    # int twApi_SetConnectTimeout(uint32_t timeout)
    lib.twApi_SetConnectTimeout.argtypes = [ctypes.c_uint32]
    lib.twApi_SetConnectTimeout.restype = ctypes.c_int

    # int twApi_SetConnectRetries(signed char retries)
    lib.twApi_SetConnectRetries.argtypes = [ctypes.c_int8]
    lib.twApi_SetConnectRetries.restype = ctypes.c_int

    # int twApi_SetGatewayName(const char* input_name)
    lib.twApi_SetGatewayName.argtypes = [ctypes.c_char_p]
    lib.twApi_SetGatewayName.restype = ctypes.c_int

    # int twApi_SetGatewayType(const char* input_type)
    lib.twApi_SetGatewayType.argtypes = [ctypes.c_char_p]
    lib.twApi_SetGatewayType.restype = ctypes.c_int

    # ========================================================================
    # TLS / Security
    # ========================================================================

    # void twApi_SetSelfSignedOk()
    lib.twApi_SetSelfSignedOk.argtypes = []
    lib.twApi_SetSelfSignedOk.restype = None

    # void twApi_DisableCertValidation()
    lib.twApi_DisableCertValidation.argtypes = []
    lib.twApi_DisableCertValidation.restype = None

    # void twApi_LoadCACert(const char* file, int type)
    # Exported by twCSdk.dll but left unbound here for a long time, which made
    # it impossible to hand the SDK a trust anchor from Python. It is the ONLY
    # way to do so: this OpenSSL build never calls
    # SSL_CTX_set_default_verify_paths, so SSL_CERT_FILE is ignored, and
    # OpenSSL does not read the Windows Trusted Root store at all. Both
    # measured against a self-signed dev server, not assumed.
    lib.twApi_LoadCACert.argtypes = [ctypes.c_char_p, ctypes.c_int]
    lib.twApi_LoadCACert.restype = None

    # void twApi_DisableEncryption()
    lib.twApi_DisableEncryption.argtypes = []
    lib.twApi_DisableEncryption.restype = None

    # void twApi_DisableWebSocketCompression()
    lib.twApi_DisableWebSocketCompression.argtypes = []
    lib.twApi_DisableWebSocketCompression.restype = None

    # int twApi_SetX509Fields(char* subject_cn, char* subject_o, char* subject_ou,
    #     char* issuer_cn, char* issuer_o, char* issuer_ou)
    lib.twApi_SetX509Fields.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
    ]
    lib.twApi_SetX509Fields.restype = ctypes.c_int

    # int twApi_IsFIPSCompatible()
    lib.twApi_IsFIPSCompatible.argtypes = []
    lib.twApi_IsFIPSCompatible.restype = ctypes.c_int

    # int twApi_EnableFipsMode()
    lib.twApi_EnableFipsMode.argtypes = []
    lib.twApi_EnableFipsMode.restype = ctypes.c_int

    # int twApi_DisableFipsMode()
    lib.twApi_DisableFipsMode.argtypes = []
    lib.twApi_DisableFipsMode.restype = ctypes.c_int

    # int twApi_IsFipsModeEnabled()
    lib.twApi_IsFipsModeEnabled.argtypes = []
    lib.twApi_IsFipsModeEnabled.restype = ctypes.c_int

    # ========================================================================
    # Proxy
    # ========================================================================

    # int twApi_InitializeWithProxy(char* host, uint16_t port, char* resource,
    #     twPasswdCallbackFunction app_key_function, char* gatewayName,
    #     uint32_t messageChunkSize, uint16_t frameSize, char autoreconnect,
    #     char* proxyHost, uint16_t proxyPort, char* proxyUser,
    #     twPasswdCallbackFunction proxyPassCallback)
    lib.twApi_InitializeWithProxy.argtypes = [
        ctypes.c_char_p, ctypes.c_uint16, ctypes.c_char_p,
        twPasswdCallbackFunction, ctypes.c_char_p,
        ctypes.c_uint32, ctypes.c_uint16, ctypes.c_char,
        ctypes.c_char_p, ctypes.c_uint16, ctypes.c_char_p,
        twPasswdCallbackFunction,
    ]
    lib.twApi_InitializeWithProxy.restype = ctypes.c_int

    # int twApi_ClearProxyInfo()
    lib.twApi_ClearProxyInfo.argtypes = []
    lib.twApi_ClearProxyInfo.restype = ctypes.c_int

    # int twApi_SetProxyInfo(char* proxyHost, uint16_t proxyPort, char* proxyUser,
    #     twPasswdCallbackFunction proxyPassCallback)
    lib.twApi_SetProxyInfo.argtypes = [
        ctypes.c_char_p, ctypes.c_uint16, ctypes.c_char_p, ctypes.c_void_p,
    ]
    lib.twApi_SetProxyInfo.restype = ctypes.c_int

    # void twApi_CleanPasswd(char* twPasswd, size_t len)
    lib.twApi_CleanPasswd.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
    lib.twApi_CleanPasswd.restype = None

    # ========================================================================
    # Connection Callbacks
    # ========================================================================

    # int twApi_RegisterConnectCallback(eventcb cb)
    lib.twApi_RegisterConnectCallback.argtypes = [eventcb]
    lib.twApi_RegisterConnectCallback.restype = ctypes.c_int

    # int twApi_RegisterCloseCallback(eventcb cb)
    lib.twApi_RegisterCloseCallback.argtypes = [eventcb]
    lib.twApi_RegisterCloseCallback.restype = ctypes.c_int

    # int twApi_RegisterPingCallback(eventcb cb)
    lib.twApi_RegisterPingCallback.argtypes = [eventcb]
    lib.twApi_RegisterPingCallback.restype = ctypes.c_int

    # int twApi_RegisterPongCallback(eventcb cb)
    lib.twApi_RegisterPongCallback.argtypes = [eventcb]
    lib.twApi_RegisterPongCallback.restype = ctypes.c_int

    # int twApi_RegisterDefaultRequestHandler(genericRequest_cb cb)
    lib.twApi_RegisterDefaultRequestHandler.argtypes = [genericRequest_cb]
    lib.twApi_RegisterDefaultRequestHandler.restype = ctypes.c_int

    # int twApi_RegisterOnAuthenticatedCallback(authEvent_cb cb, void* userdata)
    lib.twApi_RegisterOnAuthenticatedCallback.argtypes = [authEvent_cb, ctypes.c_void_p]
    lib.twApi_RegisterOnAuthenticatedCallback.restype = ctypes.c_int

    # int twApi_UnregisterOnAuthenticatedCallback(authEvent_cb cb, void* userdata)
    lib.twApi_UnregisterOnAuthenticatedCallback.argtypes = [authEvent_cb, ctypes.c_void_p]
    lib.twApi_UnregisterOnAuthenticatedCallback.restype = ctypes.c_int

    # int twApi_RegisterInitCallback(init_cb_t cb, void* userdata)
    lib.twApi_RegisterInitCallback.argtypes = [init_cb_t, ctypes.c_void_p]
    lib.twApi_RegisterInitCallback.restype = ctypes.c_int

    # int twApi_SetIsAuthenticated(char value)
    lib.twApi_SetIsAuthenticated.argtypes = [ctypes.c_char]
    lib.twApi_SetIsAuthenticated.restype = ctypes.c_int

    # char twApi_GetIsAuthenticated()
    lib.twApi_GetIsAuthenticated.argtypes = []
    lib.twApi_GetIsAuthenticated.restype = ctypes.c_char

    # ========================================================================
    # Thing Binding
    # ========================================================================

    # int twApi_BindThing(char* entityName)
    lib.twApi_BindThing.argtypes = [ctypes.c_char_p]
    lib.twApi_BindThing.restype = ctypes.c_int

    # int twApi_BindThingWithoutDefaultServices(char* entityName)
    lib.twApi_BindThingWithoutDefaultServices.argtypes = [ctypes.c_char_p]
    lib.twApi_BindThingWithoutDefaultServices.restype = ctypes.c_int

    # int twApi_BindThings(twList* entityNames)
    lib.twApi_BindThings.argtypes = [twList_p]
    lib.twApi_BindThings.restype = ctypes.c_int

    # int twApi_BindThings_Metadata_Option(twList* entityNames, char omitMetadataCallback)
    lib.twApi_BindThings_Metadata_Option.argtypes = [twList_p, ctypes.c_char]
    lib.twApi_BindThings_Metadata_Option.restype = ctypes.c_int

    # int twApi_UnbindThing(char* entityName)
    lib.twApi_UnbindThing.argtypes = [ctypes.c_char_p]
    lib.twApi_UnbindThing.restype = ctypes.c_int

    # char twApi_IsEntityBound(char* entityName)
    lib.twApi_IsEntityBound.argtypes = [ctypes.c_char_p]
    lib.twApi_IsEntityBound.restype = ctypes.c_char

    # int twApi_RegisterBindEventCallback(char* entityName, bindEvent_cb cb, void* userdata)
    lib.twApi_RegisterBindEventCallback.argtypes = [ctypes.c_char_p, bindEvent_cb, ctypes.c_void_p]
    lib.twApi_RegisterBindEventCallback.restype = ctypes.c_int

    # int twApi_UnregisterBindEventCallback(char* entityName, bindEvent_cb cb, void* userdata)
    lib.twApi_UnregisterBindEventCallback.argtypes = [ctypes.c_char_p, bindEvent_cb, ctypes.c_void_p]
    lib.twApi_UnregisterBindEventCallback.restype = ctypes.c_int

    # int twApi_RegisterSynchronizeStateEventCallback(char* entityName, synchronizeEvent_cb cb, void* userdata)
    lib.twApi_RegisterSynchronizeStateEventCallback.argtypes = [
        ctypes.c_char_p, synchronizeEvent_cb, ctypes.c_void_p
    ]
    lib.twApi_RegisterSynchronizeStateEventCallback.restype = ctypes.c_int

    # int twApi_UnregisterSynchronizeStateEventCallback(char* entityName, synchronizeEvent_cb cb, void* userdata)
    lib.twApi_UnregisterSynchronizeStateEventCallback.argtypes = [
        ctypes.c_char_p, synchronizeEvent_cb, ctypes.c_void_p
    ]
    lib.twApi_UnregisterSynchronizeStateEventCallback.restype = ctypes.c_int

    # ========================================================================
    # Property Registration & Read/Write
    # ========================================================================

    # int twApi_RegisterProperty(enum entityTypeEnum entityType, const char* entityName,
    #     const char* propertyName, enum BaseType propertyType,
    #     const char* propertyDescription, char* propertyPushType,
    #     double propertyPushThreshold, property_cb cb, void* userdata)
    lib.twApi_RegisterProperty.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int,
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_double,
        ctypes.c_void_p, ctypes.c_void_p,  # cb may be NULL
    ]
    lib.twApi_RegisterProperty.restype = ctypes.c_int

    # int twApi_RegisterPropertyCallback(enum entityTypeEnum entityType, char* entityName,
    #     char* propertyName, property_cb cb, void* userdata)
    lib.twApi_RegisterPropertyCallback.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, property_cb, ctypes.c_void_p,
    ]
    lib.twApi_RegisterPropertyCallback.restype = ctypes.c_int

    # int twApi_UnregisterPropertyCallback(char* entityName, char* propertyName, void* userdata)
    lib.twApi_UnregisterPropertyCallback.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p]
    lib.twApi_UnregisterPropertyCallback.restype = ctypes.c_int

    # int twApi_AddAspectToProperty(const char* entityName, const char* propertyName,
    #     const char* aspectName, twPrimitive* aspectValue)
    lib.twApi_AddAspectToProperty.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, twPrimitive_p,
    ]
    lib.twApi_AddAspectToProperty.restype = ctypes.c_int

    # int twApi_ReadProperty(enum entityTypeEnum entityType, char* entityName,
    #     char* propertyName, twPrimitive** result, int32_t timeout, char forceConnect)
    lib.twApi_ReadProperty.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.POINTER(twPrimitive_p), ctypes.c_int32, ctypes.c_char,
    ]
    lib.twApi_ReadProperty.restype = ctypes.c_int

    # int twApi_WriteProperty(enum entityTypeEnum entityType, const char* entityName,
    #     char* propertyName, twPrimitive* value, int32_t timeout, char forceConnect)
    lib.twApi_WriteProperty.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p,
        twPrimitive_p, ctypes.c_int32, ctypes.c_char,
    ]
    lib.twApi_WriteProperty.restype = ctypes.c_int

    # int twApi_PushProperties(enum entityTypeEnum entityType, char* entityName,
    #     propertyList* properties, int32_t timeout, char forceConnect)
    lib.twApi_PushProperties.argtypes = [
        ctypes.c_int, ctypes.c_char_p, twList_p, ctypes.c_int32, ctypes.c_char,
    ]
    lib.twApi_PushProperties.restype = ctypes.c_int

    # int twApi_DeletePropertyList(propertyList* list)
    lib.twApi_DeletePropertyList.argtypes = [twList_p]
    lib.twApi_DeletePropertyList.restype = ctypes.c_int

    # int twApi_AddPropertyToList(propertyList* proplist, char* name, twPrimitive* value, DATETIME timestamp)
    lib.twApi_AddPropertyToList.argtypes = [
        twList_p, ctypes.c_char_p, twPrimitive_p, DATETIME,
    ]
    lib.twApi_AddPropertyToList.restype = ctypes.c_int

    # int twApi_UpdatePropertyMetaData(enum entityTypeEnum entityType, char* entityName,
    #     char* propertyName, enum BaseType propertyType,
    #     const char* propertyDescription, char* propertyPushType, double propertyPushThreshold)
    lib.twApi_UpdatePropertyMetaData.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int,
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_double,
    ]
    lib.twApi_UpdatePropertyMetaData.restype = ctypes.c_int

    # ========================================================================
    # Service Registration & Invocation
    # ========================================================================

    # int twApi_RegisterService(enum entityTypeEnum entityType, const char* entityName,
    #     char* serviceName, char* serviceDescription,
    #     twDataShape* inputs, enum BaseType outputType, twDataShape* outputDataShape,
    #     service_cb cb, void* userdata)
    lib.twApi_RegisterService.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        twDataShape_p, ctypes.c_int, twDataShape_p,
        ctypes.c_void_p, ctypes.c_void_p,  # cb may be NULL
    ]
    lib.twApi_RegisterService.restype = ctypes.c_int

    # int twApi_RegisterServiceCallback(enum entityTypeEnum entityType, char* entityName,
    #     char* serviceName, service_cb cb, void* userdata)
    lib.twApi_RegisterServiceCallback.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, service_cb, ctypes.c_void_p,
    ]
    lib.twApi_RegisterServiceCallback.restype = ctypes.c_int

    # int twApi_UnregisterServiceCallback(char* entityName, char* serviceName, void* userdata)
    lib.twApi_UnregisterServiceCallback.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p]
    lib.twApi_UnregisterServiceCallback.restype = ctypes.c_int

    # int twApi_AddAspectToService(char* entityName, char* serviceName,
    #     const char* aspectName, twPrimitive* aspectValue)
    lib.twApi_AddAspectToService.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, twPrimitive_p,
    ]
    lib.twApi_AddAspectToService.restype = ctypes.c_int

    # int twApi_InvokeService(enum entityTypeEnum entityType, char* entityName,
    #     char* serviceName, twInfoTable* params, twInfoTable** result,
    #     int32_t timeout, char forceConnect)
    lib.twApi_InvokeService.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p,
        twInfoTable_p, twInfoTable_pp, ctypes.c_int32, ctypes.c_char,
    ]
    lib.twApi_InvokeService.restype = ctypes.c_int

    # int twApi_InvokeServiceAsync(enum entityTypeEnum entityType, char* entityName,
    #     char* serviceName, twInfoTable* params, char forceConnect,
    #     response_cb cb, uint32_t* messageId)
    lib.twApi_InvokeServiceAsync.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p,
        twInfoTable_p, ctypes.c_char, response_cb, ctypes.POINTER(ctypes.c_uint32),
    ]
    lib.twApi_InvokeServiceAsync.restype = ctypes.c_int

    # ========================================================================
    # Event Registration & Firing
    # ========================================================================

    # int twApi_RegisterEvent(enum entityTypeEnum entityType, char* entityName,
    #     char* eventName, char* eventDescription, twDataShape* parameters)
    lib.twApi_RegisterEvent.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, twDataShape_p,
    ]
    lib.twApi_RegisterEvent.restype = ctypes.c_int

    # int twApi_UnregisterEventCallback(char* entityName, char* eventName, void* userdata)
    lib.twApi_UnregisterEventCallback.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p]
    lib.twApi_UnregisterEventCallback.restype = ctypes.c_int

    # int twApi_AddAspectToEvent(char* entityName, char* eventName,
    #     const char* aspectName, twPrimitive* aspectValue)
    lib.twApi_AddAspectToEvent.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, twPrimitive_p,
    ]
    lib.twApi_AddAspectToEvent.restype = ctypes.c_int

    # int twApi_FireEvent(enum entityTypeEnum entityType, char* entityName,
    #     char* eventName, twInfoTable* params, int32_t timeout, char forceConnect)
    lib.twApi_FireEvent.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p,
        twInfoTable_p, ctypes.c_int32, ctypes.c_char,
    ]
    lib.twApi_FireEvent.restype = ctypes.c_int

    # ========================================================================
    # Subscribed Properties
    # ========================================================================

    # int twApi_SetSubscribedPropertyVTQ(char* entityName, char* propertyName,
    #     twPrimitive* value, DATETIME timestamp, char* quality, char fold, char pushUpdate)
    lib.twApi_SetSubscribedPropertyVTQ.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, twPrimitive_p,
        DATETIME, ctypes.c_char_p, ctypes.c_char, ctypes.c_char,
    ]
    lib.twApi_SetSubscribedPropertyVTQ.restype = ctypes.c_int

    # int twApi_SetSubscribedProperty(char* entityName, char* propertyName,
    #     twPrimitive* value, char fold, char pushUpdate)
    lib.twApi_SetSubscribedProperty.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, twPrimitive_p, ctypes.c_char, ctypes.c_char,
    ]
    lib.twApi_SetSubscribedProperty.restype = ctypes.c_int

    # int twApi_PushSubscribedProperties(char* entityName, char forceConnect)
    lib.twApi_PushSubscribedProperties.argtypes = [ctypes.c_char_p, ctypes.c_char]
    lib.twApi_PushSubscribedProperties.restype = ctypes.c_int

    # int twApi_PushSubscribedPropertiesAsync(char* entityName, char forceConnect,
    #     response_cb cb, twList** messageListRef)
    lib.twApi_PushSubscribedPropertiesAsync.argtypes = [
        ctypes.c_char_p, ctypes.c_char, response_cb, ctypes.POINTER(twList_p),
    ]
    lib.twApi_PushSubscribedPropertiesAsync.restype = ctypes.c_int

    # ========================================================================
    # Unregister Thing
    # ========================================================================

    # int twApi_UnregisterThing(char* entityName)
    lib.twApi_UnregisterThing.argtypes = [ctypes.c_char_p]
    lib.twApi_UnregisterThing.restype = ctypes.c_int

    # ========================================================================
    # Ping
    # ========================================================================

    # int twApi_SendPing(char* content)
    lib.twApi_SendPing.argtypes = [ctypes.c_char_p]
    lib.twApi_SendPing.restype = ctypes.c_int

    # ========================================================================
    # Tasker
    # ========================================================================

    # void twApi_TaskerFunction(DATETIME now, void* params)
    lib.twApi_TaskerFunction.argtypes = [DATETIME, ctypes.c_void_p]
    lib.twApi_TaskerFunction.restype = None

    # void twMessageHandler_msgHandlerTask(DATETIME now, void* params)
    # Dispatches INCOMING messages -- requests (service invokes, GetMetadata /
    # remote-metadata browse) AND responses. twApi_TaskerFunction does NOT do
    # this (it only handles pings / subscribed-property pushes / cleanup). In
    # single-threaded SDK builds (compiled without ENABLE_TASKER) the app must
    # pump this task itself. NULL params => process ALL messages (onlyResponses
    # = FALSE); a non-NULL char* TRUE would process responses only.
    try:
        lib.twMessageHandler_msgHandlerTask.argtypes = [DATETIME, ctypes.c_void_p]
        lib.twMessageHandler_msgHandlerTask.restype = None
    except AttributeError:
        pass  # not exported in this SDK build

    # int twApi_CreateTask(uint32_t runTimeIntervalMsec, twTaskFunction func)
    lib.twApi_CreateTask.argtypes = [ctypes.c_uint32, twTaskFunction]
    lib.twApi_CreateTask.restype = ctypes.c_int

    # ========================================================================
    # Offline Message Store
    # ========================================================================

    # int twApi_SetOfflineMsgStoreDir(const char* dir)
    lib.twApi_SetOfflineMsgStoreDir.argtypes = [ctypes.c_char_p]
    lib.twApi_SetOfflineMsgStoreDir.restype = ctypes.c_int

    # ========================================================================
    # Logger (twLogger.h)
    # ========================================================================

    try:
        # twLogger* twLogger_Instance()
        lib.twLogger_Instance.argtypes = []
        lib.twLogger_Instance.restype = ctypes.c_void_p

        # int twLogger_Delete()
        lib.twLogger_Delete.argtypes = []
        lib.twLogger_Delete.restype = ctypes.c_int

        # int twLogger_SetLevel(enum LogLevel level)
        lib.twLogger_SetLevel.argtypes = [ctypes.c_int]
        lib.twLogger_SetLevel.restype = ctypes.c_int

        # int twLogger_SetFunction(logging_function func)
        # Use c_void_p so NULL (None) is accepted to restore default logger.
        lib.twLogger_SetFunction.argtypes = [ctypes.c_void_p]
        lib.twLogger_SetFunction.restype = ctypes.c_int

        # int twLogger_SetIsVerbose(char val)
        lib.twLogger_SetIsVerbose.argtypes = [ctypes.c_char]
        lib.twLogger_SetIsVerbose.restype = ctypes.c_int

        # void twLog(enum LogLevel level, const char* format, ...)
        # Note: variadic -- we bind with a single string arg (pre-formatted)
        lib.twLog.argtypes = [ctypes.c_int, ctypes.c_char_p]
        lib.twLog.restype = None
    except AttributeError:
        pass

    # ========================================================================
    # OS Port -- Time functions (twOSPort.h)
    # ========================================================================

    # DATETIME twGetSystemTime(char utc)
    lib.twGetSystemTime.argtypes = [ctypes.c_char]
    lib.twGetSystemTime.restype = DATETIME

    # DATETIME twAddMilliseconds(DATETIME t1, int32_t msec)
    lib.twAddMilliseconds.argtypes = [DATETIME, ctypes.c_int32]
    lib.twAddMilliseconds.restype = DATETIME

    # void twSleepMsec(int milliseconds)
    lib.twSleepMsec.argtypes = [ctypes.c_int]
    lib.twSleepMsec.restype = None

    # char twTimeGreaterThan(DATETIME t1, DATETIME t2)
    lib.twTimeGreaterThan.argtypes = [DATETIME, DATETIME]
    lib.twTimeGreaterThan.restype = ctypes.c_char

    # char twTimeLessThan(DATETIME t1, DATETIME t2)
    lib.twTimeLessThan.argtypes = [DATETIME, DATETIME]
    lib.twTimeLessThan.restype = ctypes.c_char

    # ========================================================================
    # OS Port -- Mutex functions
    # ========================================================================

    # TW_MUTEX twMutex_Create()
    lib.twMutex_Create.argtypes = []
    lib.twMutex_Create.restype = TW_MUTEX

    # void twMutex_Delete(TW_MUTEX m)
    lib.twMutex_Delete.argtypes = [TW_MUTEX]
    lib.twMutex_Delete.restype = None

    # void twMutex_Lock(TW_MUTEX m)
    lib.twMutex_Lock.argtypes = [TW_MUTEX]
    lib.twMutex_Lock.restype = None

    # void twMutex_Unlock(TW_MUTEX m)
    lib.twMutex_Unlock.argtypes = [TW_MUTEX]
    lib.twMutex_Unlock.restype = None

    # ========================================================================
    # OS Port -- Directory functions
    # ========================================================================

    # int twDirectory_CreateFile(char* name)
    lib.twDirectory_CreateFile.argtypes = [ctypes.c_char_p]
    lib.twDirectory_CreateFile.restype = ctypes.c_int

    # int twDirectory_MoveFile(char* fromName, char* toName)
    lib.twDirectory_MoveFile.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twDirectory_MoveFile.restype = ctypes.c_int

    # int twDirectory_CopyFile(char* fromName, char* toName)
    lib.twDirectory_CopyFile.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.twDirectory_CopyFile.restype = ctypes.c_int

    # int twDirectory_DeleteFile(char* name)
    lib.twDirectory_DeleteFile.argtypes = [ctypes.c_char_p]
    lib.twDirectory_DeleteFile.restype = ctypes.c_int

    # int twDirectory_CreateDirectory(char* name)
    lib.twDirectory_CreateDirectory.argtypes = [ctypes.c_char_p]
    lib.twDirectory_CreateDirectory.restype = ctypes.c_int

    # int twDirectory_DeleteDirectory(char* name)
    lib.twDirectory_DeleteDirectory.argtypes = [ctypes.c_char_p]
    lib.twDirectory_DeleteDirectory.restype = ctypes.c_int

    # int twDirectory_GetFileInfo(char* filename, uint64_t* size, DATETIME* lastModified,
    #     char* isDirectory, char* isReadOnly)
    lib.twDirectory_GetFileInfo.argtypes = [
        ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(DATETIME),
        ctypes.POINTER(ctypes.c_char),
        ctypes.POINTER(ctypes.c_char),
    ]
    lib.twDirectory_GetFileInfo.restype = ctypes.c_int

    # int twDirectory_GetLastError()
    lib.twDirectory_GetLastError.argtypes = []
    lib.twDirectory_GetLastError.restype = ctypes.c_int

    # ========================================================================
    # OS Port -- Tasker start/stop
    # ========================================================================

    # void twTasker_Start()
    lib.twTasker_Start.argtypes = []
    lib.twTasker_Start.restype = None

    # void twTasker_Stop()
    lib.twTasker_Stop.argtypes = []
    lib.twTasker_Stop.restype = None
