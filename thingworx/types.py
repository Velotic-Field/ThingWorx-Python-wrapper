"""
Pythonic wrappers for ThingWorx C SDK data types.

Provides automatic Python <-> C type conversion, memory management,
and clean interfaces for twPrimitive, twInfoTable, twDataShape, and twLocation.
"""

import ctypes
from datetime import datetime, timezone
from collections import namedtuple

from thingworx._bindings.enums import BaseType
from thingworx._bindings.errors import TW_OK
from thingworx.exceptions import check_result, ThingWorxError

# Re-export Location as a simple namedtuple for user convenience
Location = namedtuple("Location", ["latitude", "longitude", "elevation"])


def _ensure_bytes(s):
    """Convert str to bytes (UTF-8) if needed, or return None for None."""
    if s is None:
        return None
    if isinstance(s, str):
        return s.encode("utf-8")
    return s


def _decode(b):
    """Decode bytes to str, or return None."""
    if b is None:
        return None
    if isinstance(b, bytes):
        return b.decode("utf-8", errors="replace")
    return b


def infer_base_type(value):
    """
    Pick the BaseType that best represents a Python value.

    Used when building an InfoTable from plain data with no DataShape to hand
    (see :meth:`InfoTable.from_dict`). The mapping deliberately mirrors
    :meth:`Primitive.from_value`, so a column typed here and a primitive built
    there always agree — note ``bool`` must be tested before ``int``, since
    Python's bool is a subclass of int.

    Anything unrecognised falls back to STRING, matching from_value's own
    ``str(value)`` fallback.
    """
    if isinstance(value, bool):
        return BaseType.BOOLEAN
    if isinstance(value, int):
        if -2147483648 <= value <= 2147483647:
            return BaseType.INTEGER
        return BaseType.LONG
    if isinstance(value, float):
        return BaseType.NUMBER
    if isinstance(value, str):
        return BaseType.STRING
    if isinstance(value, datetime):
        return BaseType.DATETIME
    if isinstance(value, InfoTable):
        return BaseType.INFOTABLE
    if isinstance(value, (bytes, bytearray)):
        return BaseType.BLOB
    if isinstance(value, (tuple, Location)) and len(value) >= 2:
        return BaseType.LOCATION
    return BaseType.STRING


def _datetime_to_msec(dt):
    """Convert Python datetime / epoch ms / ISO 8601 string to milliseconds since epoch (uint64)."""
    if isinstance(dt, bool):
        raise TypeError(f"Cannot convert {type(dt)} to DATETIME")
    if isinstance(dt, (int, float)):
        return int(dt)
    if isinstance(dt, datetime):
        return int(dt.timestamp() * 1000)
    if isinstance(dt, str):
        s = dt[:-1] + "+00:00" if dt.endswith("Z") else dt
        try:
            parsed = datetime.fromisoformat(s)
        except ValueError as e:
            raise TypeError(f"Cannot parse {dt!r} as ISO 8601 datetime: {e}") from e
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return int(parsed.timestamp() * 1000)
    raise TypeError(f"Cannot convert {type(dt)} to DATETIME")


def _msec_to_datetime(msec):
    """Convert milliseconds since epoch to Python datetime (UTC)."""
    return datetime.fromtimestamp(msec / 1000.0, tz=timezone.utc)


class Primitive:
    """
    Wraps a twPrimitive* with automatic memory management and Python type conversion.

    Usage:
        p = Primitive.from_string("hello")
        p = Primitive.from_number(3.14)
        p = Primitive.from_integer(42)
        p = Primitive.from_boolean(True)
        p = Primitive.from_datetime(datetime.now())
        p = Primitive.from_location(Location(40.0, -74.0, 0.0))

        # Access the underlying pointer (for passing to C functions)
        c_ptr = p.ptr

        # Convert back to Python
        value = p.value
    """

    def __init__(self, ptr, owns=True):
        """
        Wrap an existing twPrimitive pointer.

        Args:
            ptr: ctypes pointer to twPrimitive.
            owns: If True, this object will call twPrimitive_Delete on cleanup.
        """
        self._ptr = ptr
        self._owns = owns

    @property
    def ptr(self):
        """Return the raw ctypes pointer."""
        return self._ptr

    @property
    def base_type(self):
        """Return the BaseType enum of this primitive."""
        if not self._ptr:
            return BaseType.NOTHING
        return BaseType(self._ptr.contents.type)

    @property
    def value(self):
        """Extract the Python value from this primitive based on its type."""
        if not self._ptr:
            return None

        from thingworx._bindings import lib
        bt = self.base_type
        val = self._ptr.contents.val

        if bt in (BaseType.STRING, BaseType.XML, BaseType.JSON, BaseType.QUERY,
                  BaseType.HYPERLINK, BaseType.IMAGELINK, BaseType.PASSWORD,
                  BaseType.HTML, BaseType.TEXT, BaseType.TAGS, BaseType.GUID,
                  BaseType.THINGNAME, BaseType.PROPERTYNAME, BaseType.SERVICENAME,
                  BaseType.EVENTNAME, BaseType.DATASHAPENAME):
            return _decode(val.bytes.data)
        elif bt == BaseType.NUMBER:
            return val.number
        elif bt == BaseType.INTEGER:
            return val.integer
        elif bt == BaseType.LONG:
            return val.long64
        elif bt == BaseType.BOOLEAN:
            return bool(ord(val.boolean) if isinstance(val.boolean, bytes) else val.boolean)
        elif bt == BaseType.DATETIME:
            return _msec_to_datetime(val.datetime)
        elif bt == BaseType.LOCATION:
            loc = val.location
            return Location(loc.latitude, loc.longitude, loc.elevation)
        elif bt in (BaseType.BLOB, BaseType.IMAGE):
            if val.bytes.data and val.bytes.len > 0:
                return ctypes.string_at(val.bytes.data, val.bytes.len)
            return b""
        elif bt == BaseType.INFOTABLE:
            if val.infotable:
                from thingworx._bindings.types import twInfoTable_p
                it_ptr = ctypes.cast(val.infotable, twInfoTable_p)
                return InfoTable(it_ptr, owns=False)
            return None
        elif bt == BaseType.NOTHING:
            return None
        else:
            # For other named types, try string extraction
            if val.bytes.data:
                return _decode(val.bytes.data)
            return None

    def release(self):
        """Release ownership of the underlying pointer (caller takes ownership)."""
        self._owns = False
        return self._ptr

    def close(self):
        """Explicitly free the underlying C primitive."""
        if self._ptr and self._owns:
            from thingworx._bindings import lib
            lib.twPrimitive_Delete(self._ptr)
        self._ptr = None
        self._owns = False

    def __del__(self):
        self.close()

    def __repr__(self):
        if not self._ptr:
            return "Primitive(None)"
        return f"Primitive({self.base_type.name}, {self.value!r})"

    # ========================================================================
    # Factory methods
    # ========================================================================

    @classmethod
    def from_string(cls, value):
        from thingworx._bindings import lib
        p = lib.twPrimitive_CreateFromString(_ensure_bytes(value), 1)
        if not p:
            raise ThingWorxError(0, "Failed to create string primitive")
        return cls(p)

    @classmethod
    def from_number(cls, value):
        from thingworx._bindings import lib
        p = lib.twPrimitive_CreateFromNumber(float(value))
        if not p:
            raise ThingWorxError(0, "Failed to create number primitive")
        return cls(p)

    @classmethod
    def from_integer(cls, value):
        from thingworx._bindings import lib
        p = lib.twPrimitive_CreateFromInteger(int(value))
        if not p:
            raise ThingWorxError(0, "Failed to create integer primitive")
        return cls(p)

    @classmethod
    def from_long(cls, value):
        from thingworx._bindings import lib
        p = lib.twPrimitive_CreateFromLong(int(value))
        if not p:
            raise ThingWorxError(0, "Failed to create long primitive")
        return cls(p)

    @classmethod
    def from_boolean(cls, value):
        from thingworx._bindings import lib
        p = lib.twPrimitive_CreateFromBoolean(1 if value else 0)
        if not p:
            raise ThingWorxError(0, "Failed to create boolean primitive")
        return cls(p)

    @classmethod
    def from_datetime(cls, value):
        from thingworx._bindings import lib
        msec = _datetime_to_msec(value)
        p = lib.twPrimitive_CreateFromDatetime(msec)
        if not p:
            raise ThingWorxError(0, "Failed to create datetime primitive")
        return cls(p)

    @classmethod
    def from_location(cls, lat_or_loc, lon=None, elev=0.0):
        from thingworx._bindings import lib
        from thingworx._bindings.types import twLocation
        if isinstance(lat_or_loc, (tuple, Location)):
            lat, lon, elev = lat_or_loc[0], lat_or_loc[1], lat_or_loc[2] if len(lat_or_loc) > 2 else 0.0
        else:
            lat = lat_or_loc
        loc = twLocation(latitude=float(lat), longitude=float(lon), elevation=float(elev))
        p = lib.twPrimitive_CreateFromLocation(ctypes.byref(loc))
        if not p:
            raise ThingWorxError(0, "Failed to create location primitive")
        return cls(p)

    @classmethod
    def from_blob(cls, data, is_image=False):
        from thingworx._bindings import lib
        if isinstance(data, str):
            data = data.encode("utf-8")
        p = lib.twPrimitive_CreateFromBlob(data, len(data), 1 if is_image else 0, 1)
        if not p:
            raise ThingWorxError(0, "Failed to create blob primitive")
        return cls(p)

    @classmethod
    def from_value(cls, value, base_type=None):
        """
        Auto-detect Python type and create the appropriate primitive.

        If base_type is specified, use that. Otherwise infer from the Python type.
        """
        if base_type is not None:
            return cls._from_typed_value(value, base_type)

        if value is None:
            from thingworx._bindings import lib
            return cls(lib.twPrimitive_Create())
        elif isinstance(value, bool):
            return cls.from_boolean(value)
        elif isinstance(value, int):
            if -2147483648 <= value <= 2147483647:
                return cls.from_integer(value)
            else:
                return cls.from_long(value)
        elif isinstance(value, float):
            return cls.from_number(value)
        elif isinstance(value, str):
            return cls.from_string(value)
        elif isinstance(value, datetime):
            return cls.from_datetime(value)
        elif isinstance(value, (tuple, Location)) and len(value) >= 2:
            return cls.from_location(value)
        elif isinstance(value, (bytes, bytearray)):
            return cls.from_blob(value)
        elif isinstance(value, InfoTable):
            from thingworx._bindings import lib
            p = lib.twPrimitive_CreateFromInfoTable(value.ptr)
            if not p:
                raise ThingWorxError(0, "Failed to create infotable primitive")
            return cls(p)
        else:
            return cls.from_string(str(value))

    @classmethod
    def _from_typed_value(cls, value, base_type):
        """Create a primitive with a specific BaseType."""
        bt = BaseType(base_type)
        if bt in (BaseType.STRING, BaseType.TEXT, BaseType.XML, BaseType.JSON,
                  BaseType.HTML, BaseType.HYPERLINK, BaseType.GUID):
            return cls.from_string(str(value) if value is not None else "")
        elif bt == BaseType.NUMBER:
            return cls.from_number(float(value) if value is not None else 0.0)
        elif bt == BaseType.INTEGER:
            return cls.from_integer(int(value) if value is not None else 0)
        elif bt == BaseType.LONG:
            return cls.from_long(int(value) if value is not None else 0)
        elif bt == BaseType.BOOLEAN:
            return cls.from_boolean(bool(value))
        elif bt == BaseType.DATETIME:
            return cls.from_datetime(value if value is not None else 0)
        elif bt == BaseType.LOCATION:
            if value is None:
                return cls.from_location(0.0, 0.0, 0.0)
            return cls.from_location(value)
        elif bt in (BaseType.BLOB, BaseType.IMAGE):
            return cls.from_blob(value if value else b"", is_image=(bt == BaseType.IMAGE))
        elif bt == BaseType.INFOTABLE:
            if value is None:
                from thingworx._bindings import lib
                return cls(lib.twPrimitive_Create())
            if isinstance(value, InfoTable):
                from thingworx._bindings import lib
                p = lib.twPrimitive_CreateFromInfoTable(value.ptr)
                if not p:
                    raise ThingWorxError(0, "Failed to create infotable primitive")
                return cls(p)
            # Anything else passed for an INFOTABLE column is a caller error;
            # stringify so the pipeline never explodes.
            return cls.from_string(str(value))
        else:
            return cls.from_string(str(value) if value is not None else "")


class DataShape:
    """
    Builder for twDataShape with automatic memory management.

    Usage:
        ds = (DataShape()
            .add_entry("name", BaseType.STRING, description="Item name")
            .add_entry("value", BaseType.NUMBER)
            .add_entry("active", BaseType.BOOLEAN))

        # Access pointer for C functions
        c_ptr = ds.ptr
    """

    def __init__(self, ptr=None, owns=True):
        self._ptr = ptr
        self._owns = owns
        self._entries = []  # Track entry names for reference

    @property
    def ptr(self):
        return self._ptr

    def add_entry(self, name, base_type, description=None):
        """
        Add a field entry to the data shape.

        Args:
            name: Field name (str).
            base_type: BaseType enum value.
            description: Optional field description.

        Returns:
            self (for chaining).
        """
        from thingworx._bindings import lib

        entry = lib.twDataShapeEntry_Create(
            _ensure_bytes(name),
            _ensure_bytes(description),
            int(base_type),
        )
        if not entry:
            raise ThingWorxError(0, f"Failed to create DataShapeEntry '{name}'")

        if self._ptr is None:
            # First entry creates the DataShape
            self._ptr = lib.twDataShape_Create(entry)
            self._owns = True
            if not self._ptr:
                lib.twDataShapeEntry_Delete(entry)
                raise ThingWorxError(0, "Failed to create DataShape")
        else:
            rc = lib.twDataShape_AddEntry(self._ptr, entry)
            if rc != TW_OK:
                lib.twDataShapeEntry_Delete(entry)
                check_result(rc, f"Failed to add entry '{name}' to DataShape")

        self._entries.append(name)
        return self

    def release(self):
        """Release ownership -- caller is now responsible for freeing."""
        self._owns = False
        return self._ptr

    def close(self):
        if self._ptr and self._owns:
            from thingworx._bindings import lib
            lib.twDataShape_Delete(self._ptr)
        self._ptr = None
        self._owns = False

    def __del__(self):
        self.close()

    def __repr__(self):
        return f"DataShape({self._entries})"


class InfoTable:
    """
    Pythonic wrapper for twInfoTable with dict-like row access.

    Usage:
        # Create from DataShape
        ds = DataShape().add_entry("temp", BaseType.NUMBER)
        it = InfoTable(ds)
        it.add_row({"temp": 72.5})

        # Read values
        temp = it.get_number("temp", row=0)
        name = it.get_string("name", row=0)

        # Convenience creators
        it = InfoTable.from_string("result", "hello")
        it = InfoTable.from_number("value", 3.14)

        # Iterate rows
        for row_idx in range(it.row_count):
            print(it.get_number("temp", row=row_idx))
    """

    def __init__(self, ptr_or_shape=None, owns=True):
        """
        Create an InfoTable from a DataShape, an existing pointer, or empty.

        Args:
            ptr_or_shape: A DataShape instance, a ctypes twInfoTable pointer, or None.
            owns: Whether this object owns (and should free) the pointer.
        """
        from thingworx._bindings import lib

        if ptr_or_shape is None:
            self._ptr = None
            self._owns = False
        elif isinstance(ptr_or_shape, DataShape):
            ds_ptr = ptr_or_shape.release()  # InfoTable takes ownership of DataShape
            self._ptr = lib.twInfoTable_Create(ds_ptr)
            self._owns = True
            if not self._ptr:
                raise ThingWorxError(0, "Failed to create InfoTable from DataShape")
        else:
            # Assume it's a ctypes pointer
            self._ptr = ptr_or_shape
            self._owns = owns

    @property
    def ptr(self):
        return self._ptr

    @property
    def row_count(self):
        if not self._ptr or not self._ptr.contents.rows:
            return 0
        return self._ptr.contents.rows.contents.count

    @property
    def fields(self):
        """
        The DataShape's columns, in order, as [(name, BaseType), ...].

        This is what makes a *received* InfoTable self-describing: the typed
        getters all require a field name, so without this you can only read a
        result whose columns you already knew. Returns [] when there is no
        pointer or no DataShape.
        """
        from thingworx._bindings import lib
        from thingworx._bindings.types import twDataShapeEntry

        if not self._ptr or not self._ptr.contents.ds:
            return []

        ds = self._ptr.contents.ds
        out = []
        entry_node = lib.twList_Next(ds.contents.entries, None)
        while entry_node:
            dse = ctypes.cast(entry_node.contents.value, ctypes.POINTER(twDataShapeEntry))
            out.append((_decode(dse.contents.name), BaseType(dse.contents.type)))
            entry_node = lib.twList_Next(ds.contents.entries, entry_node)
        return out

    @property
    def field_names(self):
        """The DataShape's column names, in order."""
        return [name for name, _ in self.fields]

    def to_dict(self, row=0):
        """Return one row as a {field_name: python_value} dict."""
        return {name: self.get(name, row) for name, _ in self.fields}

    def to_dicts(self):
        """
        Return every row as a list of {field_name: python_value} dicts.

        The generic counterpart to add_row(dict): together they let an
        InfoTable round-trip through plain Python data without the caller
        knowing the schema in advance.
        """
        return [self.to_dict(i) for i in range(self.row_count)]

    def __iter__(self):
        """Iterate rows as dicts."""
        for i in range(self.row_count):
            yield self.to_dict(i)

    # NOTE: deliberately no __len__ — adding one would make an empty InfoTable
    # falsy, silently changing the meaning of existing `if infotable:` checks.
    # Use row_count.

    def add_row(self, values):
        """
        Add a row of values to the InfoTable.

        Args:
            values: dict mapping field names to Python values. Missing keys are
                    filled with the type's zero value.
        """
        from thingworx._bindings import lib

        if not isinstance(values, dict):
            raise TypeError("add_row expects a dict of {field_name: value}")

        fields = self.fields
        if not fields:
            raise ThingWorxError(0, "InfoTable has no DataShape")

        # Column order comes from the DataShape, not from the dict.
        row = None
        for index, (field_name, field_type) in enumerate(fields):
            prim = Primitive.from_value(values.get(field_name), field_type)
            if index == 0:
                row = lib.twInfoTableRow_Create(prim.release())
            else:
                lib.twInfoTableRow_AddEntry(row, prim.release())

        if row:
            rc = lib.twInfoTable_AddRow(self._ptr, row)
            check_result(rc, "Failed to add row to InfoTable")

    # ========================================================================
    # Typed getters
    # ========================================================================

    def get_string(self, name, row=0):
        from thingworx._bindings import lib
        val = ctypes.c_char_p()
        rc = lib.twInfoTable_GetString(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_string('{name}', row={row})")
        return _decode(val.value)

    def get_number(self, name, row=0):
        from thingworx._bindings import lib
        val = ctypes.c_double()
        rc = lib.twInfoTable_GetNumber(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_number('{name}', row={row})")
        return val.value

    def get_integer(self, name, row=0):
        from thingworx._bindings import lib
        val = ctypes.c_int32()
        rc = lib.twInfoTable_GetInteger(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_integer('{name}', row={row})")
        return val.value

    def get_boolean(self, name, row=0):
        from thingworx._bindings import lib
        val = ctypes.c_char()
        rc = lib.twInfoTable_GetBoolean(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_boolean('{name}', row={row})")
        return bool(ord(val.value) if isinstance(val.value, bytes) else val.value)

    def get_datetime(self, name, row=0):
        from thingworx._bindings import lib
        from thingworx._bindings.types import DATETIME
        val = DATETIME()
        rc = lib.twInfoTable_GetDatetime(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_datetime('{name}', row={row})")
        return _msec_to_datetime(val.value)

    def get_location(self, name, row=0):
        from thingworx._bindings import lib
        from thingworx._bindings.types import twLocation
        val = twLocation()
        rc = lib.twInfoTable_GetLocation(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_location('{name}', row={row})")
        return Location(val.latitude, val.longitude, val.elevation)

    def get_blob(self, name, row=0):
        from thingworx._bindings import lib
        val = ctypes.c_char_p()
        length = ctypes.c_int32()
        rc = lib.twInfoTable_GetBlob(
            self._ptr, _ensure_bytes(name), row,
            ctypes.byref(val), ctypes.byref(length)
        )
        check_result(rc, f"get_blob('{name}', row={row})")
        if val.value and length.value > 0:
            return ctypes.string_at(val.value, length.value)
        return b""

    def get_primitive(self, name, row=0):
        """Get a raw Primitive wrapper (non-owning) for a field."""
        from thingworx._bindings import lib
        from thingworx._bindings.types import twPrimitive_p
        val = twPrimitive_p()
        rc = lib.twInfoTable_GetPrimitive(self._ptr, _ensure_bytes(name), row, ctypes.byref(val))
        check_result(rc, f"get_primitive('{name}', row={row})")
        return Primitive(val, owns=False)

    def get(self, name, row=0):
        """Get a Python value by field name, auto-detecting the type."""
        prim = self.get_primitive(name, row)
        return prim.value

    # ========================================================================
    # Convenience constructors
    # ========================================================================

    @classmethod
    def from_string(cls, name, value):
        from thingworx._bindings import lib
        p = lib.twInfoTable_CreateFromString(_ensure_bytes(name), _ensure_bytes(value), 1)
        if not p:
            raise ThingWorxError(0, "Failed to create InfoTable from string")
        return cls(p, owns=True)

    @classmethod
    def from_number(cls, name, value):
        from thingworx._bindings import lib
        p = lib.twInfoTable_CreateFromNumber(_ensure_bytes(name), float(value))
        if not p:
            raise ThingWorxError(0, "Failed to create InfoTable from number")
        return cls(p, owns=True)

    @classmethod
    def from_integer(cls, name, value):
        from thingworx._bindings import lib
        p = lib.twInfoTable_CreateFromInteger(_ensure_bytes(name), int(value))
        if not p:
            raise ThingWorxError(0, "Failed to create InfoTable from integer")
        return cls(p, owns=True)

    @classmethod
    def from_boolean(cls, name, value):
        from thingworx._bindings import lib
        p = lib.twInfoTable_CreateFromBoolean(_ensure_bytes(name), 1 if value else 0)
        if not p:
            raise ThingWorxError(0, "Failed to create InfoTable from boolean")
        return cls(p, owns=True)

    @classmethod
    def from_datetime(cls, name, value):
        from thingworx._bindings import lib
        p = lib.twInfoTable_CreateFromDatetime(_ensure_bytes(name), _datetime_to_msec(value))
        if not p:
            raise ThingWorxError(0, "Failed to create InfoTable from datetime")
        return cls(p, owns=True)

    @classmethod
    def from_dict(cls, values, datashape=None, skip_none=True):
        """
        Create a single-row InfoTable from a dict.

        This is the shape service parameters take: one row, one column per
        argument. Without an explicit ``datashape`` each column's BaseType is
        inferred from the Python value (see :func:`infer_base_type`), which
        covers ordinary service arguments; pass a DataShape when the platform
        expects a type inference can't reach (e.g. LONG vs INTEGER, or a
        DATETIME supplied as a string).

        Args:
            values: dict of {field_name: python_value}.
            datashape: optional DataShape fixing column names, order and types.
            skip_none: when True (default) and no DataShape is given, keys whose
                value is None are omitted entirely rather than sent as empty.
                This is what makes optional service parameters work: an omitted
                argument lets ThingWorx apply its own default, whereas an empty
                one overrides it.

        Returns:
            InfoTable with exactly one row (or zero rows if nothing remained).
        """
        if not isinstance(values, dict):
            raise TypeError("from_dict expects a dict of {field_name: value}")

        if datashape is None:
            items = [
                (k, v) for k, v in values.items() if not (skip_none and v is None)
            ]
            if not items:
                # No columns means no DataShape is possible; an empty InfoTable
                # is the faithful representation of "no arguments".
                return cls()
            datashape = DataShape()
            for key, value in items:
                datashape.add_entry(key, infer_base_type(value))

        table = cls(datashape)
        table.add_row(values)
        return table

    @classmethod
    def from_rows(cls, rows, datashape=None, skip_none=True):
        """
        Create a multi-row InfoTable from a list of dicts.

        The inverse of :meth:`to_dicts`. Without a DataShape, columns are taken
        from the first row (all rows must therefore share a schema); with one,
        every row is coerced to it.
        """
        rows = list(rows)
        if not rows:
            return cls(datashape) if datashape is not None else cls()

        if datashape is None:
            first = {
                k: v for k, v in rows[0].items() if not (skip_none and v is None)
            }
            if not first:
                return cls()
            datashape = DataShape()
            for key, value in first.items():
                datashape.add_entry(key, infer_base_type(value))

        table = cls(datashape)
        for row in rows:
            table.add_row(row)
        return table

    @classmethod
    def from_primitive(cls, name, primitive):
        """Create an InfoTable from a Primitive instance."""
        from thingworx._bindings import lib
        if isinstance(primitive, Primitive):
            p = lib.twInfoTable_CreateFromPrimitive(_ensure_bytes(name), primitive.release())
        else:
            p = lib.twInfoTable_CreateFromPrimitive(_ensure_bytes(name), primitive)
        if not p:
            raise ThingWorxError(0, "Failed to create InfoTable from primitive")
        return cls(p, owns=True)

    def release(self):
        """Release ownership of the pointer."""
        self._owns = False
        return self._ptr

    def copy(self):
        """Create a full (deep) copy of this InfoTable."""
        from thingworx._bindings import lib
        p = lib.twInfoTable_FullCopy(self._ptr)
        if not p:
            raise ThingWorxError(0, "Failed to copy InfoTable")
        return InfoTable(p, owns=True)

    def close(self):
        if self._ptr and self._owns:
            from thingworx._bindings import lib
            lib.twInfoTable_Delete(self._ptr)
        self._ptr = None
        self._owns = False

    def __del__(self):
        self.close()

    def __repr__(self):
        return f"InfoTable(rows={self.row_count})"
