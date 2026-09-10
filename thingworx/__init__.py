"""
ThingWorx C SDK Python Wrapper
==============================

A complete Python wrapper for the ThingWorx C SDK (twCSdk.so / twCSdk.dll).

Quick Start:
    from thingworx import ThingWorxClient, Thing, DataShape, InfoTable, BaseType

    with ThingWorxClient(host="platform.example.com", port=443,
                         app_key="your-key") as client:
        client.set_self_signed_ok()
        client.connect()

        thing = Thing(client, "MyEdgeThing")
        thing.register_property("Temperature", BaseType.NUMBER)
        thing.bind()

        thing.set_subscribed_property("Temperature", 72.5)
        thing.push_subscribed_properties()
"""

# Enums
from thingworx._bindings.enums import (
    BaseType,
    EntityType,
    MsgCode,
    MsgType,
    CharacteristicType,
    LogLevel,
)

# Exceptions
from thingworx.exceptions import (
    ThingWorxError,
    InvalidParameterError,
    MemoryAllocationError,
    ConnectionError,
    AuthenticationError,
    TimeoutError,
    NotFoundError,
    ApiNotInitializedError,
    TlsError,
    FileTransferError,
    TunnelError,
    check_result,
)

# High-level types
from thingworx.types import (
    Primitive,
    InfoTable,
    DataShape,
    Location,
    infer_base_type,
)

# Client and Thing
from thingworx.client import ThingWorxClient
from thingworx.thing import Thing

# File Transfer and Tunneling
from thingworx.file_transfer import FileTransferManager, TunnelManager

__version__ = "1.0.0"

__all__ = [
    # Enums
    "BaseType", "EntityType", "MsgCode", "MsgType",
    "CharacteristicType", "LogLevel",
    # Exceptions
    "ThingWorxError", "InvalidParameterError", "MemoryAllocationError",
    "ConnectionError", "AuthenticationError", "TimeoutError",
    "NotFoundError", "ApiNotInitializedError", "TlsError",
    "FileTransferError", "TunnelError", "check_result",
    # Types
    "Primitive", "InfoTable", "DataShape", "Location", "infer_base_type",
    # Client
    "ThingWorxClient", "Thing",
    # Managers
    "FileTransferManager", "TunnelManager",
]
