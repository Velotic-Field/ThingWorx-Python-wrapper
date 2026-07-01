"""
ThingWorx exception hierarchy.

Maps C SDK error codes to Python exceptions for clean error handling.
"""

from thingworx._bindings.errors import (
    TW_OK, error_name,
    TW_INVALID_PARAM, TW_ERROR_ALLOCATING_MEMORY,
    TW_WEBSOCKET_NOT_CONNECTED, TW_ERROR_INITIALIZING_WEBSOCKET,
    TW_TIMEOUT_INITIALIZING_WEBSOCKET, TW_TIMEOUT_READING_FROM_SOCKET,
    TW_HOST_NOT_FOUND, TW_SOCKET_INIT_ERROR,
    TW_ERROR_CONNECTING_TO_PROXY, TW_INVALID_PROXY_CREDENTIALS,
    TW_UNAUTHORIZED, TW_FORBIDDEN,
    TW_NOT_FOUND, TW_ERROR_ITEM_DOES_NOT_EXIST,
    TW_NULL_OR_INVALID_API_SINGLETON, TW_NULL_API_SINGLETON,
    TW_ERROR_INITIALIZING_API,
    TW_COMM_ERROR, TW_COMM_TIMEOUT,
    TW_REQUEST_TIMEOUT, TW_GATEWAY_TIMEOUT,
    TW_INVALID_SSL_CERT, TW_ERROR_CREATING_SSL_CTX,
    TW_TLS_ERROR_INITIALIZING, TW_TLS_ERROR_LOADING_FILE,
    TW_TLS_ERROR_HOSTNAME_VALIDATION,
    TW_FILE_XFER_MANAGER_NOT_INITIALIZED, TW_FILE_NOT_FOUND,
    TW_TUNNEL_MANAGER_NOT_INITIALIZED, TW_TUNNEL_CREATION_FAILED,
    TW_SUBSCRIBED_PROPERTY_NOT_FOUND,
)


class ThingWorxError(Exception):
    """Base exception for all ThingWorx SDK errors."""

    def __init__(self, code, message=None):
        self.code = code
        self.name = error_name(code)
        if message:
            super().__init__(f"{self.name} ({code}): {message}")
        else:
            super().__init__(f"{self.name} ({code})")


class InvalidParameterError(ThingWorxError):
    """Raised when an invalid parameter is passed to an SDK function."""
    pass


class MemoryAllocationError(ThingWorxError):
    """Raised when the SDK fails to allocate memory."""
    pass


class ConnectionError(ThingWorxError):
    """Raised for connection-related errors (WebSocket, socket, proxy)."""
    pass


class AuthenticationError(ThingWorxError):
    """Raised for authentication/authorization failures."""
    pass


class TimeoutError(ThingWorxError):
    """Raised when an operation times out."""
    pass


class NotFoundError(ThingWorxError):
    """Raised when a requested entity, item, or property is not found."""
    pass


class ApiNotInitializedError(ThingWorxError):
    """Raised when the API singleton is not initialized."""
    pass


class TlsError(ThingWorxError):
    """Raised for TLS/SSL-related errors."""
    pass


class FileTransferError(ThingWorxError):
    """Raised for file transfer errors."""
    pass


class TunnelError(ThingWorxError):
    """Raised for tunneling errors."""
    pass


# Mapping from error code -> specific exception class
_ERROR_CLASS_MAP = {
    TW_INVALID_PARAM: InvalidParameterError,
    TW_ERROR_ALLOCATING_MEMORY: MemoryAllocationError,

    TW_WEBSOCKET_NOT_CONNECTED: ConnectionError,
    TW_ERROR_INITIALIZING_WEBSOCKET: ConnectionError,
    TW_HOST_NOT_FOUND: ConnectionError,
    TW_SOCKET_INIT_ERROR: ConnectionError,
    TW_ERROR_CONNECTING_TO_PROXY: ConnectionError,
    TW_INVALID_PROXY_CREDENTIALS: ConnectionError,
    TW_COMM_ERROR: ConnectionError,

    TW_UNAUTHORIZED: AuthenticationError,
    TW_FORBIDDEN: AuthenticationError,

    TW_TIMEOUT_INITIALIZING_WEBSOCKET: TimeoutError,
    TW_TIMEOUT_READING_FROM_SOCKET: TimeoutError,
    TW_COMM_TIMEOUT: TimeoutError,
    TW_REQUEST_TIMEOUT: TimeoutError,
    TW_GATEWAY_TIMEOUT: TimeoutError,

    TW_NOT_FOUND: NotFoundError,
    TW_ERROR_ITEM_DOES_NOT_EXIST: NotFoundError,
    TW_SUBSCRIBED_PROPERTY_NOT_FOUND: NotFoundError,

    TW_NULL_OR_INVALID_API_SINGLETON: ApiNotInitializedError,
    TW_NULL_API_SINGLETON: ApiNotInitializedError,
    TW_ERROR_INITIALIZING_API: ApiNotInitializedError,

    TW_INVALID_SSL_CERT: TlsError,
    TW_ERROR_CREATING_SSL_CTX: TlsError,
    TW_TLS_ERROR_INITIALIZING: TlsError,
    TW_TLS_ERROR_LOADING_FILE: TlsError,
    TW_TLS_ERROR_HOSTNAME_VALIDATION: TlsError,

    TW_FILE_XFER_MANAGER_NOT_INITIALIZED: FileTransferError,
    TW_FILE_NOT_FOUND: FileTransferError,

    TW_TUNNEL_MANAGER_NOT_INITIALIZED: TunnelError,
    TW_TUNNEL_CREATION_FAILED: TunnelError,
}


def check_result(rc, context=None):
    """
    Check a ThingWorx SDK return code and raise an appropriate exception if non-zero.

    Args:
        rc: Integer return code from a C SDK function.
        context: Optional string describing what operation was attempted.

    Returns:
        TW_OK (0) if successful.

    Raises:
        ThingWorxError (or subclass) if rc != TW_OK.
    """
    if rc == TW_OK:
        return rc

    exc_class = _ERROR_CLASS_MAP.get(rc, ThingWorxError)
    raise exc_class(rc, context)
