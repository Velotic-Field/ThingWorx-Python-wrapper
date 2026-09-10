"""
High-level Thing class for managing ThingWorx edge Things.

Provides property registration, service registration, event management,
subscribed properties, and decorator-based handler registration.
"""

import ctypes

from thingworx._bindings.enums import BaseType, EntityType, MsgCode
from thingworx._bindings.errors import TW_OK
from thingworx._bindings.callbacks import (
    property_cb as property_cb_type,
    service_cb as service_cb_type,
    bindEvent_cb as bind_cb_type,
)
from thingworx.exceptions import check_result, ThingWorxError
from thingworx.types import (
    Primitive, InfoTable, DataShape,
    _ensure_bytes, _decode,
)

# Global set to prevent GC of C callback instances
_alive_callbacks = []

# No-op property callback used when a property is registered without a handler.
# The SDK 3.2.0 does not accept a NULL property_cb — it must be a valid callable.
@property_cb_type
def _noop_property_cb(entity_name, prop_name, value_pp, is_write, userdata):
    return int(MsgCode.SUCCESS)

_alive_callbacks.append(_noop_property_cb)


class Thing:
    """
    Represents a ThingWorx edge Thing.

    Usage:
        thing = Thing(client, "MyEdgeThing")

        # Register a property
        thing.register_property("Temperature", BaseType.NUMBER,
                                description="Current temperature",
                                push_type="ALWAYS")

        # Register a property handler with decorator
        @thing.property_handler("Temperature", BaseType.NUMBER)
        def handle_temp(entity, prop_name, value, is_write):
            if is_write:
                set_temperature(value)
                return MsgCode.SUCCESS
            return MsgCode.SUCCESS  # value is set via subscribed properties

        # Register a service with decorator
        @thing.service_handler(
            name="Add",
            inputs=DataShape().add_entry("a", BaseType.NUMBER).add_entry("b", BaseType.NUMBER),
            output_type=BaseType.NUMBER,
        )
        def add_service(entity, service_name, params):
            a = params.get_number("a")
            b = params.get_number("b")
            return InfoTable.from_number("result", a + b)

        # Bind the thing
        thing.bind()

        # Read/write remote properties
        value = thing.read_property("Temperature")
        thing.write_property("SetPoint", 72.5)

        # Fire events
        thing.register_event("Alert", DataShape().add_entry("message", BaseType.STRING))
        thing.fire_event("Alert", {"message": "Sensor threshold exceeded"})

        # Subscribed properties
        thing.set_subscribed_property("Temperature", 72.5)
        thing.push_subscribed_properties()
    """

    def __init__(self, client, name, entity_type=EntityType.THING):
        """
        Create a Thing instance.

        Args:
            client: A ThingWorxClient instance (must be initialized).
            name: The Thing name as registered on the platform.
            entity_type: Entity type (default TW_THING).
        """
        from thingworx._bindings import lib
        self._lib = lib
        self._client = client
        self._name = name
        self._name_bytes = name.encode("utf-8")
        self._entity_type = int(entity_type)
        self._bound = False
        self._callbacks = {}  # Keep callback refs alive
        self._properties = {}  # name -> BaseType
        self._services = {}   # name -> info dict

    @property
    def name(self):
        return self._name

    @property
    def is_bound(self):
        try:
            result = self._lib.twApi_IsEntityBound(self._name_bytes)
            return bool(ord(result)) if result else False
        except Exception:
            return False

    # ========================================================================
    # Binding
    # ========================================================================

    def bind(self):
        """Bind this Thing to the ThingWorx platform."""
        rc = self._lib.twApi_BindThing(self._name_bytes)
        check_result(rc, f"BindThing('{self._name}')")
        self._bound = True

    def unbind(self):
        """Unbind this Thing from the platform."""
        try:
            rc = self._lib.twApi_UnbindThing(self._name_bytes)
            check_result(rc, f"UnbindThing('{self._name}')")
        except Exception:
            pass
        self._bound = False

    def on_bind(self, callback):
        """
        Register a callback for bind/unbind events.

        Args:
            callback: Callable(entity_name: str, is_bound: bool) -> None
        """
        @bind_cb_type
        def _wrapper(entity_name, is_bound, userdata):
            try:
                callback(_decode(entity_name), bool(is_bound))
            except Exception:
                pass

        self._callbacks["bind_event"] = _wrapper
        _alive_callbacks.append(_wrapper)
        self._lib.twApi_RegisterBindEventCallback(self._name_bytes, _wrapper, None)

    # ========================================================================
    # Property Registration
    # ========================================================================

    def register_property(self, name, base_type, description=None,
                          push_type="ALWAYS", push_threshold=0.0,
                          handler=None):
        """
        Register a property on this Thing.

        Args:
            name: Property name.
            base_type: BaseType enum value.
            description: Optional description.
            push_type: Push type string ("ALWAYS", "VALUE", "NEVER").
            push_threshold: Change threshold for VALUE push type.
            handler: Optional property callback function.
        """
        cb = None
        if handler:
            cb = self._wrap_property_handler(name, handler)

        rc = self._lib.twApi_RegisterProperty(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            int(base_type),
            _ensure_bytes(description),
            _ensure_bytes(push_type),
            push_threshold,
            cb if cb else _noop_property_cb,
            None,
        )
        check_result(rc, f"RegisterProperty('{name}')")
        self._properties[name] = base_type

    def property_handler(self, name, base_type, description=None,
                         push_type="ALWAYS", push_threshold=0.0):
        """
        Decorator to register a property with a handler function.

        The handler should have signature:
            def handler(entity_name: str, prop_name: str, value: any, is_write: bool) -> MsgCode

        For reads: set the value via subscribed properties or return it in the InfoTable.
        For writes: receive the new value and process it.

        Usage:
            @thing.property_handler("Temperature", BaseType.NUMBER)
            def handle_temp(entity, prop_name, value, is_write):
                return MsgCode.SUCCESS
        """
        def decorator(func):
            self.register_property(name, base_type, description,
                                   push_type, push_threshold, handler=func)
            return func
        return decorator

    def _wrap_property_handler(self, name, handler):
        """Wrap a Python property handler into a C callback."""
        from thingworx._bindings.types import twInfoTable_p

        @property_cb_type
        def _c_callback(entity_name, prop_name, value_pp, is_write, userdata):
            try:
                entity = _decode(entity_name)
                prop = _decode(prop_name)
                is_w = bool(is_write)

                if is_w and value_pp and value_pp.contents:
                    # Write: extract the value from the InfoTable
                    it = InfoTable(value_pp.contents, owns=False)
                    py_value = it.get(prop, row=0) if it.row_count > 0 else None
                else:
                    py_value = None

                result = handler(entity, prop, py_value, is_w)

                if isinstance(result, int):
                    return result
                return int(MsgCode.SUCCESS)
            except Exception:
                return int(MsgCode.INTERNAL_SERVER_ERROR)

        key = f"prop_{name}"
        self._callbacks[key] = _c_callback
        _alive_callbacks.append(_c_callback)
        return _c_callback

    # ========================================================================
    # Service Registration
    # ========================================================================

    def register_service(self, name, handler, inputs=None,
                         output_type=BaseType.NOTHING, output_datashape=None,
                         description=None):
        """
        Register a service on this Thing.

        Args:
            name: Service name.
            handler: Callback function.
            inputs: DataShape for input parameters (or None).
            output_type: BaseType of the service output.
            output_datashape: DataShape for output if output_type is INFOTABLE.
            description: Optional description.
        """
        cb = self._wrap_service_handler(name, handler)

        input_ds = inputs.release() if isinstance(inputs, DataShape) else inputs
        output_ds = output_datashape.release() if isinstance(output_datashape, DataShape) else output_datashape

        rc = self._lib.twApi_RegisterService(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            _ensure_bytes(description),
            input_ds,
            int(output_type),
            output_ds,
            cb,
            None,
        )
        check_result(rc, f"RegisterService('{name}')")
        self._services[name] = {"output_type": output_type}

    def service_handler(self, name, inputs=None, output_type=BaseType.NOTHING,
                        output_datashape=None, description=None):
        """
        Decorator to register a service with a handler function.

        The handler should have signature:
            def handler(entity_name: str, service_name: str, params: InfoTable) -> InfoTable

        Usage:
            @thing.service_handler(
                name="Add",
                inputs=DataShape().add_entry("a", BaseType.NUMBER).add_entry("b", BaseType.NUMBER),
                output_type=BaseType.NUMBER,
            )
            def add(entity, service_name, params):
                a = params.get_number("a")
                b = params.get_number("b")
                return InfoTable.from_number("result", a + b)
        """
        def decorator(func):
            self.register_service(name, func, inputs, output_type,
                                  output_datashape, description)
            return func
        return decorator

    def _wrap_service_handler(self, name, handler):
        """Wrap a Python service handler into a C callback."""
        from thingworx._bindings.types import twInfoTable_p, twInfoTable_pp

        @service_cb_type
        def _c_callback(entity_name, service_name, params, content_pp, userdata):
            try:
                entity = _decode(entity_name)
                svc = _decode(service_name)

                # Wrap the input params (non-owning)
                py_params = InfoTable(params, owns=False) if params else None

                # Call the Python handler
                result = handler(entity, svc, py_params)

                # Set the output content
                if result is not None and content_pp:
                    if isinstance(result, InfoTable):
                        content_pp[0] = result.release()
                    elif isinstance(result, dict):
                        # Auto-create InfoTable from dict -- requires knowledge of output shape
                        # For now, just handle simple single-value cases
                        pass

                return int(MsgCode.SUCCESS)
            except Exception:
                return int(MsgCode.INTERNAL_SERVER_ERROR)

        key = f"svc_{name}"
        self._callbacks[key] = _c_callback
        _alive_callbacks.append(_c_callback)
        return _c_callback

    # ========================================================================
    # Remote Property Read/Write
    # ========================================================================

    def read_property(self, name, timeout=10000, force_connect=False):
        """
        Read a property value from the platform.

        Args:
            name: Property name to read.
            timeout: Timeout in milliseconds.
            force_connect: Force connection if not connected.

        Returns:
            The Python value of the property.
        """
        from thingworx._bindings.types import twPrimitive_p
        result_ptr = twPrimitive_p()

        rc = self._lib.twApi_ReadProperty(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            ctypes.byref(result_ptr),
            timeout,
            1 if force_connect else 0,
        )
        check_result(rc, f"ReadProperty('{self._name}', '{name}')")

        if result_ptr:
            prim = Primitive(result_ptr, owns=True)
            return prim.value
        return None

    def write_property(self, name, value, base_type=None, timeout=10000, force_connect=False):
        """
        Write a property value to the platform.

        Args:
            name: Property name to write.
            value: Python value to write.
            base_type: Optional BaseType hint (auto-detected if None).
            timeout: Timeout in milliseconds.
            force_connect: Force connection if not connected.
        """
        if base_type is None:
            base_type = self._properties.get(name)

        prim = Primitive.from_value(value, base_type)

        rc = self._lib.twApi_WriteProperty(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            prim.release(),  # SDK takes ownership
            timeout,
            1 if force_connect else 0,
        )
        check_result(rc, f"WriteProperty('{self._name}', '{name}')")

    # ========================================================================
    # Remote Service Invocation
    # ========================================================================

    def invoke_service(self, name, params=None, timeout=10000, force_connect=False):
        """
        Invoke a service on the platform.

        Args:
            name: Service name.
            params: InfoTable of input parameters, a dict (converted via
                    InfoTable.from_dict, with column types inferred from the
                    values), or None for a service taking no arguments. Pass an
                    InfoTable built against an explicit DataShape when the
                    platform expects a type inference can't reach.
            timeout: Timeout in milliseconds.
            force_connect: Force connection if not connected.

        Returns:
            InfoTable with the service result, or None.

        Raises:
            TypeError: if params is neither an InfoTable, a dict, nor None.
        """
        from thingworx._bindings.types import twInfoTable_p

        params_ptr = None
        # Bound until after the call: dropping the last reference to the
        # converted table would free the pointer handed to the C API.
        params_table = None
        if isinstance(params, InfoTable):
            params_ptr = params.ptr
        elif isinstance(params, dict):
            params_table = InfoTable.from_dict(params)
            params_ptr = params_table.ptr
        elif params is not None:
            raise TypeError(
                "invoke_service params must be an InfoTable, dict or None, "
                f"got {type(params).__name__}"
            )

        result_ptr = twInfoTable_p()

        rc = self._lib.twApi_InvokeService(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            params_ptr,
            ctypes.byref(result_ptr),
            timeout,
            1 if force_connect else 0,
        )
        check_result(rc, f"InvokeService('{self._name}', '{name}')")

        if result_ptr:
            return InfoTable(result_ptr, owns=True)
        return None

    # ========================================================================
    # Events
    # ========================================================================

    def register_event(self, name, datashape=None, description=None):
        """
        Register an event on this Thing.

        Args:
            name: Event name.
            datashape: DataShape describing the event payload.
            description: Optional description.
        """
        ds_ptr = None
        if isinstance(datashape, DataShape):
            ds_ptr = datashape.release()
        elif datashape is not None:
            ds_ptr = datashape

        rc = self._lib.twApi_RegisterEvent(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            _ensure_bytes(description),
            ds_ptr,
        )
        check_result(rc, f"RegisterEvent('{name}')")

    def fire_event(self, name, data=None, timeout=10000, force_connect=False):
        """
        Fire an event to the platform.

        Args:
            name: Event name.
            data: InfoTable or dict of event payload data.
            timeout: Timeout in milliseconds.
            force_connect: Force connection if not connected.
        """
        params_ptr = None
        if isinstance(data, InfoTable):
            params_ptr = data.ptr
        elif isinstance(data, dict) and data:
            # Build a simple InfoTable from the dict
            # Determine types from values
            ds = DataShape()
            for k, v in data.items():
                if isinstance(v, bool):
                    ds.add_entry(k, BaseType.BOOLEAN)
                elif isinstance(v, int):
                    ds.add_entry(k, BaseType.INTEGER)
                elif isinstance(v, float):
                    ds.add_entry(k, BaseType.NUMBER)
                elif isinstance(v, str):
                    ds.add_entry(k, BaseType.STRING)
                else:
                    ds.add_entry(k, BaseType.STRING)
            it = InfoTable(ds)
            it.add_row(data)
            params_ptr = it.release()

        rc = self._lib.twApi_FireEvent(
            self._entity_type,
            self._name_bytes,
            _ensure_bytes(name),
            params_ptr,
            timeout,
            1 if force_connect else 0,
        )
        check_result(rc, f"FireEvent('{self._name}', '{name}')")

    # ========================================================================
    # Subscribed Properties
    # ========================================================================

    def set_subscribed_property(self, name, value, base_type=None,
                                fold=True, push_update=False):
        """
        Set a subscribed (managed) property value.

        Args:
            name: Property name.
            value: Python value.
            base_type: Optional BaseType hint.
            fold: Enable property folding (default True).
            push_update: Immediately push the update (default False).
        """
        if base_type is None:
            base_type = self._properties.get(name)

        prim = Primitive.from_value(value, base_type)

        rc = self._lib.twApi_SetSubscribedProperty(
            self._name_bytes,
            _ensure_bytes(name),
            prim.release(),  # SDK takes ownership
            1 if fold else 0,
            1 if push_update else 0,
        )
        check_result(rc, f"SetSubscribedProperty('{self._name}', '{name}')")

    def push_subscribed_properties(self, force_connect=False):
        """Push all pending subscribed property changes to the platform."""
        rc = self._lib.twApi_PushSubscribedProperties(
            self._name_bytes,
            1 if force_connect else 0,
        )
        check_result(rc, f"PushSubscribedProperties('{self._name}')")

    # ========================================================================
    # Cleanup
    # ========================================================================

    def unregister(self):
        """Unbind and unregister this Thing and all its properties/services/events."""
        try:
            self._lib.twApi_UnbindThing(self._name_bytes)
        except Exception:
            pass
        try:
            self._lib.twApi_UnregisterThing(self._name_bytes)
        except Exception:
            pass
        for cb in self._callbacks.values():
            try:
                _alive_callbacks.remove(cb)
            except (ValueError, TypeError):
                pass
        self._callbacks.clear()

    def __repr__(self):
        try:
            status = "bound" if self.is_bound else "unbound"
        except Exception:
            status = "unknown"
        return f"Thing('{self._name}', {status}, props={list(self._properties.keys())})"
