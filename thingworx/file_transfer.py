"""
High-level file transfer and tunnel management.
"""

import ctypes
from thingworx._bindings.errors import TW_OK
from thingworx._bindings.callbacks import file_cb as file_cb_type, tunnel_cb as tunnel_cb_type
from thingworx.exceptions import check_result
from thingworx.types import _ensure_bytes, _decode

_alive_callbacks = []


class FileTransferManager:
    """
    Manages file transfers between edge and ThingWorx platform.

    Usage:
        ftm = FileTransferManager(client)
        ftm.add_virtual_dir("MyThing", "uploads", "/data/uploads")
        ftm.send_file("MyThing", "/data/reports", "report.csv",
                       "MyThing", "uploads", "report.csv", timeout=30000)

        @ftm.on_file_received(filter="*.csv")
        def handle_csv(is_received, info):
            print(f"File {'received' if is_received else 'sent'}: {info}")
    """

    def __init__(self, client):
        from thingworx._bindings import lib
        self._lib = lib
        self._client = client
        self._callbacks = {}

        rc = self._lib.twFileManager_Create()
        check_result(rc, "twFileManager_Create")

    @property
    def is_enabled(self):
        return bool(ord(self._lib.twFileManager_IsEnabled()))

    def add_virtual_dir(self, thing_name, dir_name, path):
        """Map a local directory to a virtual directory on a Thing."""
        rc = self._lib.twFileManager_AddVirtualDir(
            _ensure_bytes(thing_name),
            _ensure_bytes(dir_name),
            _ensure_bytes(path),
        )
        check_result(rc, f"AddVirtualDir('{thing_name}', '{dir_name}')")

    def remove_virtual_dir(self, thing_name, dir_name):
        """Remove a virtual directory mapping."""
        rc = self._lib.twFileManager_RemoveVirtualDir(
            _ensure_bytes(thing_name),
            _ensure_bytes(dir_name),
        )
        check_result(rc, f"RemoveVirtualDir('{thing_name}', '{dir_name}')")

    def send_file(self, source_repo, source_path, source_file,
                  target_repo, target_path, target_file,
                  timeout=30000, async_transfer=False):
        """
        Send a file to the platform.

        Args:
            source_repo: Source repository (Thing name).
            source_path: Source directory path.
            source_file: Source filename.
            target_repo: Target repository (Thing name).
            target_path: Target directory path.
            target_file: Target filename.
            timeout: Transfer timeout in milliseconds.
            async_transfer: If True, transfer runs asynchronously.

        Returns:
            The transfer id (str) assigned by the SDK.

        Note:
            ``tid`` is a caller-supplied OUTPUT buffer (char*), not optional --
            the SDK's pre-flight rejects NULL with "Missing parameters" /
            TW_INVALID_PARAM (101). We pass a 256-byte buffer and read it back.
        """
        tid_buf = ctypes.create_string_buffer(256)
        rc = self._lib.twFileManager_SendFile(
            _ensure_bytes(source_repo),
            _ensure_bytes(source_path),
            _ensure_bytes(source_file),
            _ensure_bytes(target_repo),
            _ensure_bytes(target_path),
            _ensure_bytes(target_file),
            timeout,
            1 if async_transfer else 0,
            tid_buf,  # OUT: transfer id (must not be NULL)
        )
        check_result(rc, "SendFile")
        return _decode(tid_buf.value)

    def get_file(self, source_repo, source_path, source_file,
                 target_repo, target_path, target_file,
                 timeout=30000, async_transfer=False):
        """
        Download a file from the platform.

        Args are the same as send_file but in reverse direction.

        Returns:
            The transfer id (str) assigned by the SDK.

        Note:
            ``tid`` is a caller-supplied OUTPUT buffer (char*) and must not be
            NULL (see send_file).
        """
        tid_buf = ctypes.create_string_buffer(256)
        rc = self._lib.twFileManager_GetFile(
            _ensure_bytes(source_repo),
            _ensure_bytes(source_path),
            _ensure_bytes(source_file),
            _ensure_bytes(target_repo),
            _ensure_bytes(target_path),
            _ensure_bytes(target_file),
            timeout,
            1 if async_transfer else 0,
            tid_buf,  # OUT: transfer id (must not be NULL)
        )
        check_result(rc, "GetFile")
        return _decode(tid_buf.value)

    def on_file_received(self, filter_pattern=None, once_only=False):
        """
        Decorator to register a file transfer callback.

        Args:
            filter_pattern: Optional filename filter (e.g., "*.csv").
            once_only: If True, callback fires only once.

        The handler should have signature:
            def handler(is_received: bool, transfer_info: dict) -> None
        """
        def decorator(func):
            @file_cb_type
            def _wrapper(file_rcvd, fti, userdata):
                try:
                    is_rcvd = bool(ord(file_rcvd)) if file_rcvd else False
                    info = {}
                    if fti:
                        c = fti.contents
                        # isComplete is a c_char -> a 1-byte bytes; bool(b'\x00')
                        # is truthy, so compare the byte value explicitly.
                        is_complete = c.isComplete not in (b"\x00", 0, None)
                        info = {
                            "source_repo": _decode(c.sourceRepository),
                            "source_path": _decode(c.sourcePath),
                            "source_file": _decode(c.sourceFile),
                            "target_repo": _decode(c.targetRepository),
                            "target_path": _decode(c.targetPath),
                            "target_file": _decode(c.targetFile),
                            "state": _decode(c.state),
                            "transfer_id": _decode(c.transferId),
                            "is_complete": is_complete,
                            "size": c.size,
                        }
                    func(is_rcvd, info)
                except Exception:
                    pass

            key = f"file_{filter_pattern or 'all'}"
            self._callbacks[key] = _wrapper
            _alive_callbacks.append(_wrapper)

            self._lib.twFileManager_RegisterFileCallback(
                _wrapper,
                _ensure_bytes(filter_pattern),
                1 if once_only else 0,
                None,
            )
            return func
        return decorator

    def check_stalled(self):
        """Check for and clean up stalled transfers."""
        self._lib.twFileManager_CheckStalledTransfers()

    def close(self):
        """Delete the file transfer manager."""
        try:
            self._lib.twFileManager_Delete()
        except Exception:
            pass
        for cb in self._callbacks.values():
            try:
                _alive_callbacks.remove(cb)
            except (ValueError, TypeError):
                pass
        self._callbacks.clear()


class TunnelManager:
    """
    Manages tunnels between edge and ThingWorx platform.

    Usage:
        tm = TunnelManager(client)

        @tm.on_tunnel_event
        def handle_tunnel(started, tunnel_id, thing_name, peer_name):
            if started:
                print(f"Tunnel started: {tunnel_id}")
            else:
                print(f"Tunnel stopped: {tunnel_id}")
    """

    def __init__(self, client):
        from thingworx._bindings import lib
        self._lib = lib
        self._client = client
        self._callbacks = {}

        rc = self._lib.twTunnelManager_Create()
        check_result(rc, "twTunnelManager_Create")

    def stop_all(self):
        """Stop all active tunnels."""
        rc = self._lib.twTunnelManager_StopAllTunnels()
        check_result(rc, "StopAllTunnels")

    def on_tunnel_event(self, callback):
        """
        Register (or decorate) a tunnel event callback.

        The handler should have signature:
            def handler(started: bool, tunnel_id: str, thing_name: str, peer_name: str) -> None

        Can be used as a decorator:
            @tm.on_tunnel_event
            def handle(started, tid, thing, peer): ...

        Or called directly:
            tm.on_tunnel_event(my_handler)
        """
        @tunnel_cb_type
        def _wrapper(started, tid, thing_name, peer_name, userdata):
            try:
                callback(
                    bool(started),
                    _decode(tid),
                    _decode(thing_name),
                    _decode(peer_name),
                )
            except Exception:
                pass

        self._callbacks["tunnel"] = _wrapper
        _alive_callbacks.append(_wrapper)
        self._lib.twTunnelManager_RegisterTunnelCallback(_wrapper, None, None)

        return callback  # Support decorator usage

    def set_proxy(self, host, port, user=None, password=None):
        """Configure proxy for tunnel connections."""
        from thingworx._bindings.callbacks import twPasswdCallbackFunction
        from thingworx.client import ThingWorxClient

        proxy_pass_cb = None
        if password:
            proxy_pass_cb = ThingWorxClient._make_passwd_callback(password)
            _alive_callbacks.append(proxy_pass_cb)

        self._lib.twTunnelManager_SetProxyInfo(
            _ensure_bytes(host), port,
            _ensure_bytes(user), proxy_pass_cb,
        )

    def set_self_signed_ok(self, enabled=True):
        self._lib.twTunnelManager_SetSelfSignedOk(1 if enabled else 0)

    def disable_cert_validation(self, disabled=True):
        self._lib.twTunnelManager_DisableCertValidation(1 if disabled else 0)

    def close(self):
        """Delete the tunnel manager."""
        try:
            self._lib.twTunnelManager_Delete()
        except Exception:
            pass
        for cb in self._callbacks.values():
            try:
                _alive_callbacks.remove(cb)
            except (ValueError, TypeError):
                pass
        self._callbacks.clear()
