"""
High-level ThingWorx client for connection lifecycle management.

Handles initialization, connection, disconnection, tasker thread,
TLS configuration, and proxy settings.
"""

import ctypes
import threading
import time

from thingworx._bindings.enums import LogLevel
from thingworx._bindings.errors import TW_OK
from thingworx._bindings.callbacks import twPasswdCallbackFunction, eventcb
from thingworx.exceptions import check_result, ThingWorxError


# Global set to prevent GC of callback objects
_alive_callbacks = []


class ThingWorxClient:
    """
    Main client for connecting to a ThingWorx platform instance.

    Usage:
        client = ThingWorxClient(
            host="myplatform.example.com",
            port=443,
            app_key="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        )
        client.set_self_signed_ok()  # for dev servers
        client.connect(timeout=10000, retries=3)

        # ... register things, properties, services ...

        client.disconnect()

    Context manager:
        with ThingWorxClient(host="...", port=443, app_key="...") as client:
            client.connect()
            # ...
        # auto-disconnects and cleans up
    """

    def __init__(self, host, port=443, app_key=None, resource="/Thingworx/WS",
                 gateway_name=None, gateway_type=None,
                 message_chunk_size=8192, frame_size=8192, auto_reconnect=True,
                 encryption=True, cert_validation=True, self_signed_ok=False,
                 ca_cert=None,
                 offline_msg_store_dir=None, offline_msg_queue_size=None,
                 tasker_interval=0.005):
        """
        Initialize the ThingWorx API singleton.

        Args:
            host: ThingWorx server hostname.
            port: Server port (default 443 for HTTPS, 8016 for HTTP).
            app_key: Application key string for authentication.
            resource: WebSocket resource path (usually "/Thingworx/WS").
            gateway_name: Optional gateway name for this edge.
            gateway_type: Optional gateway type identifier.
            message_chunk_size: Max message chunk size in bytes.
            frame_size: WebSocket frame size in bytes.
            auto_reconnect: Enable automatic reconnection.
            encryption: Enable TLS encryption (default True).
                        Set to False for non-secure connections (e.g. port 8016).
            cert_validation: Enable certificate validation (default True).
            self_signed_ok: Accept self-signed certificates (default False).
            ca_cert: Path to a PEM certificate to trust as the anchor. Required
                        for a server whose certificate is not signed by a public
                        CA -- self_signed_ok alone does NOT make such a server
                        verify, and there is no ambient trust store to fall back
                        on (SSL_CERT_FILE and the Windows Trusted Root store are
                        both ignored by this SDK's OpenSSL).
            offline_msg_store_dir: Directory for offline message storage.
                        Requires SDK compiled with ENABLE_OFFLINE_MSG_STORE_RAM
                        or ENABLE_OFFLINE_MSG_STORE_FILE.
            offline_msg_queue_size: Max offline message queue size in bytes.
                        Default is 16384 (16 KB). Set higher for more buffering
                        when the server may be down for minutes.
                        Must be set BEFORE Initialize (handled automatically).
        """
        # Lazy-initialize bindings
        from thingworx._bindings import initialize
        self._lib = initialize()

        self._host = host
        self._port = port
        self._app_key = app_key
        self._tasker_thread = None
        self._tasker_running = False
        # How often to pump twApi_TaskerFunction. The SDK reads the socket and
        # dispatches INCOMING requests (service invokes, GetMetadata) from this
        # loop, so it must run frequently -- the vendor examples use ~5ms. Too
        # slow (e.g. 500ms) and ThingWorx times out GetMetadata / service calls.
        self._tasker_interval = tasker_interval
        self._connected = False
        self._callbacks = {}

        # Create the password callback
        if app_key is None:
            raise ValueError("app_key is required. Provide your ThingWorx Application Key.")
        self._app_key_cb = self._make_passwd_callback(app_key)
        _alive_callbacks.append(self._app_key_cb)

        # Modify twcfg BEFORE Initialize (these are read during init)
        if offline_msg_queue_size is not None or offline_msg_store_dir is not None:
            self._configure_twcfg(
                offline_msg_queue_size=offline_msg_queue_size,
                offline_msg_store_dir=offline_msg_store_dir,
            )


        # Initialize the API singleton. Delete any leftover singleton first.
        try:
            self._lib.twApi_Delete()
        except Exception:
            pass
        rc = self._lib.twApi_Initialize(
            host.encode("utf-8"),
            port,
            resource.encode("utf-8"),
            self._app_key_cb,
            gateway_name.encode("utf-8") if gateway_name else None,
            message_chunk_size,
            frame_size,
            1 if auto_reconnect else 0,
        )
        check_result(rc, "twApi_Initialize")

        # Apply security settings (must be after Initialize, before Connect)
        if not encryption:
            self._lib.twApi_DisableEncryption()
        if not cert_validation:
            self._lib.twApi_DisableCertValidation()
        if self_signed_ok:
            self._lib.twApi_SetSelfSignedOk()
        if ca_cert:
            self.load_ca_cert(ca_cert)

        # Set offline store dir via API (also works after Initialize)
        if offline_msg_store_dir is not None:
            self.set_offline_msg_store_dir(offline_msg_store_dir)

        if gateway_type:
            self._lib.twApi_SetGatewayType(gateway_type.encode("utf-8"))

        # Store registered callback instances to prevent GC
        self._callbacks = {}

    def _configure_twcfg(self, offline_msg_queue_size=None, offline_msg_store_dir=None):
        """
        Modify the global twcfg struct BEFORE twApi_Initialize reads it.

        The twcfg struct is a global C variable. We access it via ctypes
        to change settings that are only read during initialization.
        """
        try:
            # Access the global twcfg symbol from the DLL
            twcfg_ptr = ctypes.c_void_p.in_dll(self._lib, "twcfg")

            if offline_msg_queue_size is not None:
                # offline_msg_queue_size is a uint32_t at a known offset in twConfig.
                # We calculate the offset by counting the fields before it.
                # Fields before offline_msg_queue_size in twConfig:
                #   char(1) + char(1) + char(1) + char(1) + char(1) = 5 bytes
                #   + padding to align pointer(8) = 8 bytes
                #   + const char* tw_uri (8 bytes on x64)
                #   + uint32 max_message_size (4)
                #   + uint16 message_chunk_size (2) + pad(2)
                #   + uint32 max_ws_tunnel_message_size (4)
                #   + uint32 default_message_timeout (4)
                #   + uint32 ping_rate (4)
                #   + uint32 pong_timeout (4)
                #   + uint32 stale_msg_cleanup_rate (4)
                #   + uint32 connect_timeout (4)
                #   + int16 connect_retries (2) + pad(1)
                #   + uint8 duty_cycle (1)
                #   + uint32 duty_cycle_period (4)
                #   + uint16 stream_block_size (2) + pad(2)
                #   + uint32 file_xfer_block_size (4) + pad(4)
                #   + uint64 file_xfer_max_file_size (8)
                #   + uint16 file_xfer_md5_block_size (2) + pad(2)
                #   + uint32 file_xfer_timeout (4)
                #   + char* file_xfer_staging_dir (8)
                #   -> offline_msg_queue_size (uint32)
                #
                # Instead of manually computing offsets (fragile!),
                # use ctypes Structure to mirror the layout:
                self._set_twcfg_queue_size(offline_msg_queue_size)

        except (ValueError, AttributeError) as e:
            # twcfg symbol not found -- SDK may not export it
            pass

    def _set_twcfg_queue_size(self, size):
        """Set twcfg.offline_msg_queue_size via the ctypes Structure mirror."""
        from thingworx._bindings.types import DATETIME

        # Mirror the twConfig struct layout to calculate field offsets
        class twConfig(ctypes.Structure):
            _fields_ = [
                ("tasker_enabled", ctypes.c_char),
                ("file_xfer_enabled", ctypes.c_char),
                ("tunneling_enabled", ctypes.c_char),
                ("offline_msg_store", ctypes.c_char),
                ("subscribed_props_enabled", ctypes.c_char),
                ("tw_uri", ctypes.c_char_p),
                ("max_message_size", ctypes.c_uint32),
                ("message_chunk_size", ctypes.c_uint16),
                ("max_ws_tunnel_message_size", ctypes.c_uint32),
                ("default_message_timeout", ctypes.c_uint32),
                ("ping_rate", ctypes.c_uint32),
                ("pong_timeout", ctypes.c_uint32),
                ("stale_msg_cleanup_rate", ctypes.c_uint32),
                ("connect_timeout", ctypes.c_uint32),
                ("connect_retries", ctypes.c_int16),
                ("duty_cycle", ctypes.c_uint8),
                ("duty_cycle_period", ctypes.c_uint32),
                ("stream_block_size", ctypes.c_uint16),
                ("file_xfer_block_size", ctypes.c_uint32),
                ("file_xfer_max_file_size", ctypes.c_uint64),
                ("file_xfer_md5_block_size", ctypes.c_uint16),
                ("file_xfer_timeout", ctypes.c_uint32),
                ("file_xfer_staging_dir", ctypes.c_char_p),
                ("offline_msg_queue_size", ctypes.c_uint32),
                ("subscribed_props_queue_size", ctypes.c_uint32),
            ]

        try:
            cfg = twConfig.in_dll(self._lib, "twcfg")
            cfg.offline_msg_queue_size = size
        except (ValueError, AttributeError):
            pass  # Symbol not exported

    @staticmethod
    def _make_passwd_callback(key_string):
        """Create a twPasswdCallbackFunction that writes key_string into the buffer."""
        key_bytes = key_string.encode("utf-8") if isinstance(key_string, str) else key_string

        @twPasswdCallbackFunction
        def _cb(buf, max_size):
            # buf is POINTER(c_char) -- a writable char* buffer from the C SDK.
            # Write the key bytes directly into it.
            n = min(len(key_bytes), max_size - 1)
            for i in range(n):
                buf[i] = key_bytes[i:i+1]
            buf[n] = b'\x00'

        return _cb

    # ========================================================================
    # Connection
    # ========================================================================

    def connect(self, timeout=10000, retries=3):
        """
        Connect to the ThingWorx platform.

        Args:
            timeout: Connection timeout in milliseconds.
            retries: Number of connection retry attempts.
        """
        rc = self._lib.twApi_Connect(timeout, retries)
        check_result(rc, "twApi_Connect")
        self._connected = True
        self._start_tasker()

    def disconnect(self, reason="Python client disconnect"):
        """Disconnect from the ThingWorx platform."""
        self._stop_tasker()
        try:
            self._lib.twApi_Disconnect(reason.encode("utf-8") if isinstance(reason, str) else reason)
        except Exception:
            pass
        self._connected = False

    @property
    def is_connected(self):
        """Check if currently connected to the platform."""
        return bool(ord(self._lib.twApi_isConnected()))

    @property
    def connection_in_progress(self):
        """Check if a connection attempt is currently in progress."""
        return bool(ord(self._lib.twApi_ConnectionInProgress()))

    def stop_connection_attempt(self):
        """Cancel an in-progress connection attempt."""
        return self._lib.twApi_StopConnectionAttempt()

    # ========================================================================
    # Tasker thread (drives the SDK's internal processing loop)
    # ========================================================================

    def _start_tasker(self):
        """Start the background tasker thread."""
        if self._tasker_running:
            return
        self._tasker_running = True
        self._tasker_thread = threading.Thread(
            target=self._tasker_loop, daemon=True, name="tw-tasker"
        )
        self._tasker_thread.start()

    def _stop_tasker(self):
        """Stop the background tasker thread."""
        self._tasker_running = False
        if self._tasker_thread and self._tasker_thread.is_alive():
            self._tasker_thread.join(timeout=5.0)
        self._tasker_thread = None

    def _tasker_loop(self):
        """Background loop that drives the SDK's two 5ms tasks (single-threaded
        model, since this DLL is built without ENABLE_TASKER):

          * twApi_TaskerFunction        -- pings, subscribed-property pushes, cleanup
          * twMessageHandler_msgHandlerTask(now, NULL) -- dispatches INCOMING
            platform requests (service invokes, GetMetadata / remote-metadata
            browse). Without this the request queue is never drained and the edge
            appears unresponsive to services/browse while still pushing properties.
        """
        while self._tasker_running:
            try:
                now = self._lib.twGetSystemTime(1)  # UTC
                self._lib.twApi_TaskerFunction(now, None)
                try:
                    self._lib.twMessageHandler_msgHandlerTask(now, None)
                except AttributeError:
                    pass  # symbol not exported in this SDK build
            except Exception:
                pass  # Don't crash the tasker thread
            time.sleep(self._tasker_interval)

    # ========================================================================
    # Configuration
    # ========================================================================

    def set_ping_rate(self, rate_ms):
        """Set the ping rate in milliseconds."""
        check_result(self._lib.twApi_SetPingRate(rate_ms), "SetPingRate")

    def set_connect_timeout(self, timeout_ms):
        """Set the connection timeout in milliseconds."""
        check_result(self._lib.twApi_SetConnectTimeout(timeout_ms), "SetConnectTimeout")

    def set_connect_retries(self, retries):
        """Set the number of connection retry attempts."""
        check_result(self._lib.twApi_SetConnectRetries(retries), "SetConnectRetries")

    def set_duty_cycle(self, duty_cycle, period_ms):
        """Set the duty cycle for connection management."""
        check_result(self._lib.twApi_SetDutyCycle(duty_cycle, period_ms), "SetDutyCycle")

    # ========================================================================
    # TLS / Security
    # ========================================================================

    def set_self_signed_ok(self):
        """Accept self-signed server certificates."""
        self._lib.twApi_SetSelfSignedOk()

    def disable_cert_validation(self):
        """Disable all certificate validation (NOT recommended for production)."""
        self._lib.twApi_DisableCertValidation()

    def load_ca_cert(self, path, filetype=1):
        """Trust the PEM certificate at `path` as a verification anchor.

        `filetype` is OpenSSL's SSL_FILETYPE: 1 = PEM (default), 2 = ASN1/DER.

        This is what makes a private or self-signed server verify. Call it
        BEFORE connect(); the TLS context is built during the connect, so a
        later call has no effect on a connection already attempted.
        """
        self._lib.twApi_LoadCACert(str(path).encode("utf-8"), int(filetype))

    def disable_encryption(self):
        """Disable TLS encryption entirely (NOT recommended for production)."""
        self._lib.twApi_DisableEncryption()

    def disable_websocket_compression(self):
        """Disable WebSocket compression."""
        self._lib.twApi_DisableWebSocketCompression()

    def set_x509_fields(self, subject_cn=None, subject_o=None, subject_ou=None,
                        issuer_cn=None, issuer_o=None, issuer_ou=None):
        """Set X.509 certificate validation fields."""
        rc = self._lib.twApi_SetX509Fields(
            subject_cn.encode() if subject_cn else None,
            subject_o.encode() if subject_o else None,
            subject_ou.encode() if subject_ou else None,
            issuer_cn.encode() if issuer_cn else None,
            issuer_o.encode() if issuer_o else None,
            issuer_ou.encode() if issuer_ou else None,
        )
        check_result(rc, "SetX509Fields")

    @property
    def is_fips_compatible(self):
        return bool(self._lib.twApi_IsFIPSCompatible())

    def enable_fips_mode(self):
        check_result(self._lib.twApi_EnableFipsMode(), "EnableFipsMode")

    def disable_fips_mode(self):
        check_result(self._lib.twApi_DisableFipsMode(), "DisableFipsMode")

    # ========================================================================
    # Proxy
    # ========================================================================

    def set_proxy(self, host, port, user=None, password=None):
        """Configure HTTP proxy settings."""
        proxy_pass_cb = None
        if password:
            proxy_pass_cb = self._make_passwd_callback(password)
            _alive_callbacks.append(proxy_pass_cb)

        rc = self._lib.twApi_SetProxyInfo(
            host.encode("utf-8"),
            port,
            user.encode("utf-8") if user else None,
            proxy_pass_cb,
        )
        check_result(rc, "SetProxyInfo")

    def clear_proxy(self):
        """Remove proxy configuration."""
        check_result(self._lib.twApi_ClearProxyInfo(), "ClearProxyInfo")

    # ========================================================================
    # Logger
    # ========================================================================

    def set_log_level(self, level):
        """
        Set the SDK log level.

        Args:
            level: LogLevel enum value (TRACE, DEBUG, INFO, WARN, ERROR).
        """
        try:
            self._lib.twLogger_SetLevel(int(level))
        except AttributeError:
            pass  # Logger may not be available

    # ========================================================================
    # Connection event callbacks
    # ========================================================================

    def on_connect(self, callback):
        """
        Register a callback for connection events.

        Args:
            callback: Callable with signature (ws, data, length) -> int.
                      For simple use, just use def on_connect(ws, data, length): return 0
        """
        @eventcb
        def _wrapper(ws, data, length):
            try:
                return callback() or 0
            except Exception:
                return 0

        self._callbacks["connect"] = _wrapper
        _alive_callbacks.append(_wrapper)
        self._lib.twApi_RegisterConnectCallback(_wrapper)

    def on_disconnect(self, callback):
        """Register a callback for disconnection events."""
        @eventcb
        def _wrapper(ws, data, length):
            try:
                return callback() or 0
            except Exception:
                return 0

        self._callbacks["close"] = _wrapper
        _alive_callbacks.append(_wrapper)
        self._lib.twApi_RegisterCloseCallback(_wrapper)

    def on_authenticated(self, callback):
        """
        Register a callback for successful authentication.

        Args:
            callback: Callable with signature (credential_type, credential_value) -> None.
        """
        from thingworx._bindings.callbacks import authEvent_cb as auth_cb_type
        from thingworx.types import _decode

        @auth_cb_type
        def _wrapper(cred_type, cred_value, userdata):
            try:
                callback(_decode(cred_type), _decode(cred_value))
            except Exception:
                pass

        self._callbacks["auth"] = _wrapper
        _alive_callbacks.append(_wrapper)
        self._lib.twApi_RegisterOnAuthenticatedCallback(_wrapper, None)

    # ========================================================================
    # Ping
    # ========================================================================

    def send_ping(self, content=""):
        """Send a ping message to the platform."""
        rc = self._lib.twApi_SendPing(content.encode("utf-8"))
        check_result(rc, "SendPing")

    # ========================================================================
    # Offline Message Store
    # ========================================================================

    def set_offline_msg_store_dir(self, directory):
        """Set the directory for offline message storage."""
        rc = self._lib.twApi_SetOfflineMsgStoreDir(directory.encode("utf-8"))
        check_result(rc, "SetOfflineMsgStoreDir")

    # ========================================================================
    # Cleanup
    # ========================================================================

    def close(self):
        """Disconnect and clean up all resources."""
        if hasattr(self, '_connected') and self._connected:
            self.disconnect()
        try:
            if hasattr(self, '_lib') and self._lib:
                self._lib.twApi_Delete()
        except Exception:
            pass
        # Clean up callback references
        if hasattr(self, '_callbacks'):
            for cb in self._callbacks.values():
                try:
                    _alive_callbacks.remove(cb)
                except (ValueError, TypeError):
                    pass
            self._callbacks.clear()
        if hasattr(self, '_app_key_cb'):
            try:
                _alive_callbacks.remove(self._app_key_cb)
            except (ValueError, TypeError):
                pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def __del__(self):
        try:
            if hasattr(self, '_connected'):
                self.close()
        except Exception:
            pass
