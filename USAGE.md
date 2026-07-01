# How to use `thingworx-python`

A practical, copy-paste guide to **packaging, installing, importing and using**
the ThingWorx C SDK Python wrapper. It walks through a complete working program
([examples/simple_thing.py](examples/simple_thing.py)) line by line.

- New to the package layout / API surface? See [README.md](README.md).
- Just want to (re)build the distribution archives? See
  ["Build / update the package"](#1-build--update-the-package) below or
  [PACKAGING.md](PACKAGING.md).

---

## 0. Prerequisites

1. **Python 3.7+** (the repo venv is 3.12).
2. **The native ThingWorx C SDK library** for your OS — the wrapper does *not*
   ship it:
   - Windows: `twCSdk.dll` + OpenSSL `libcrypto-3-x64.dll`, `libssl-3-x64.dll`
   - Linux: `libtwCSdk.so`
   - macOS: `libtwCSdk.dylib`
3. A reachable **ThingWorx platform** and an **Application Key** to authenticate.

The repo keeps the Windows DLLs at its root, so running from the repo root just
works. For installs elsewhere, point `TWCSDK_LIB_PATH` at the directory holding
the library (see [§4](#4-tell-the-wrapper-where-the-native-library-is)).

---

## 1. Build / update the package

The distribution archives live in `dist/`. Whenever you change the library,
rebuild them with the **update + pack** helper for your platform. It cleans
stale artifacts, rebuilds the sdist + wheel, prints a SHA-256 for each, and
(with `--verify` / `-Verify`) installs the wheel into a throwaway venv to prove
it imports.

**Windows (PowerShell):**

```powershell
.\update_and_pack.ps1            # rebuild dist/*.tar.gz and dist/*.whl
.\update_and_pack.ps1 -Verify    # also smoke-test the wheel in a temp venv
```

**Linux / macOS (bash):**

```bash
chmod +x update_and_pack.sh
./update_and_pack.sh             # rebuild dist/*.tar.gz and dist/*.whl
./update_and_pack.sh --verify    # also smoke-test the wheel in a temp venv
```

Result:

```
dist/thingworx_python-1.0.0.tar.gz          <- source distribution
dist/thingworx_python-1.0.0-py3-none-any.whl <- wheel
```

> The scripts prefer the repo venv interpreter (`.venv`) automatically. Override
> with `-Python <path>` / `--python <path>`. Use `-NoWheel` / `--no-wheel` to
> build only the tarball.

---

## 2. Install the library

Install the freshly built archive into whichever environment your solution runs
in. All three forms are equivalent — pick one.

**From the wheel (fastest, ship this to other machines):**

```bash
python -m pip install dist/thingworx_python-1.0.0-py3-none-any.whl
```

**From the source tarball:**

```bash
python -m pip install dist/thingworx_python-1.0.0.tar.gz
```

**From the source tree (editable, for developing the wrapper itself):**

```bash
python -m pip install -e .
```

To verify the install:

```bash
python -c "import thingworx; print('OK')"
```

This import succeeds **without** the native DLL present — the SDK library is
only loaded lazily when you construct a `ThingWorxClient` (see next section).

---

## 3. Import the library

Everything you normally need is re-exported from the top-level package:

```python
from thingworx import (
    ThingWorxClient,   # connection / lifecycle
    Thing,             # a remote thing: properties, services, events
    DataShape,         # builder for input/output shapes
    InfoTable,         # tabular values
    BaseType,          # NUMBER, STRING, BOOLEAN, INFOTABLE, ...
    MsgCode,           # SUCCESS / failure codes returned from handlers
    LogLevel,          # TRACE..FORCE log levels
    ThingWorxError,    # base exception for SDK errors
)
```

For anything not surfaced in the high-level API, the raw ctypes handle is still
reachable via `from thingworx._bindings import initialize; lib = initialize()`.

---

## 4. Tell the wrapper where the native library is

`thingworx/_bindings/loader.py` searches, in order:

1. `TWCSDK_LIB_PATH` (a directory or a full path to the lib)
2. the current working directory
3. the `thingworx/_bindings/` package directory
4. the OS loader path (`PATH` / `LD_LIBRARY_PATH` / `DYLD_LIBRARY_PATH`)

Set it once:

```powershell
# PowerShell (this session)
$env:TWCSDK_LIB_PATH = "C:\path\to\sdk"
# PowerShell (persist for your user)
[System.Environment]::SetEnvironmentVariable("TWCSDK_LIB_PATH","C:\path\to\sdk","User")
```

```bash
# bash
export TWCSDK_LIB_PATH=/opt/twx/sdk
```

On Windows, the OpenSSL DLLs (`libcrypto-3-x64.dll`, `libssl-3-x64.dll`) must
sit in the **same directory** as `twCSdk.dll`, or loading fails.

---

## 5. Create and use a Thing — walkthrough of `simple_thing.py`

[examples/simple_thing.py](examples/simple_thing.py) is a complete, runnable
edge agent: it connects, registers a property with a read/write handler, binds,
then streams a simulated temperature to the platform once per second. Below is
the same program with the *why* of each part.

### 5.1 Configure the connection

```python
PLATFORM_HOST = "localhost"
PLATFORM_PORT = 8016           # 8016 = HTTP/WS (non-secure), 443 = HTTPS/WSS
APP_KEY       = "8ffbdbbf-2611-4c09-a064-6d553fdc734d"
THING_NAME    = "PyDemo"
```

Port `8016` is the non-secure ThingWorx edge port; `443` is TLS. The example
derives `use_encryption` from the port so the same code handles both:

```python
use_encryption = (PLATFORM_PORT != 8016)
```

### 5.2 Open a client (context manager keeps the SDK alive)

```python
with ThingWorxClient(
    host=PLATFORM_HOST,
    port=PLATFORM_PORT,
    app_key=APP_KEY,
    gateway_name="PythonGateway",
    encryption=use_encryption,
    self_signed_ok=not use_encryption,   # accept self-signed on dev servers
    offline_msg_store_dir="C:\\Dev\\twx_offline",
    offline_msg_queue_size=1048576,
) as client:
    client.set_log_level(LogLevel.WARN)
```

> **Important:** always bind the client to a variable (here, the `with` target).
> A bare `ThingWorxClient(...)` with no reference is garbage-collected
> immediately; its teardown unloads the SDK and any later `lib.tw*` call faults.
> The `with` block guarantees a clean `disconnect()`/teardown on exit.

### 5.3 Create the Thing

```python
thing = Thing(client, THING_NAME)
```

`THING_NAME` must match a RemoteThing in Composer. Define the properties /
services in Composer first; the SDK binds to them and pushes values.

### 5.4 Register a property with a handler

```python
@thing.property_handler("Temperature", BaseType.NUMBER,
                        description="Current temperature",
                        push_type="ALWAYS")
def handle_temperature(entity, prop_name, value, is_write):
    global current_temperature
    if is_write:                       # platform -> edge write
        current_temperature = value
        print(f"  [Property Write] Temperature set to: {value}")
    return MsgCode.SUCCESS              # always acknowledge the request
```

The decorator registers `Temperature` as a `NUMBER` and wires this callback to
handle reads/writes coming **from** the platform. Returning `MsgCode.SUCCESS`
acknowledges the request.

### 5.5 React to bind/unbind

```python
@thing.on_bind
def on_bind(entity_name, is_bound):
    print(f"  [Bind Event] '{entity_name}' {'bound' if is_bound else 'unbound'}")
```

### 5.6 Connect, bind, then stream values

```python
client.connect(timeout=10000, retries=5)
thing.bind()

while True:
    if not client.is_connected:
        time.sleep(1); continue
    current_temperature += random.uniform(-1.5, 1.5)
    thing.write_property("Temperature", current_temperature)   # edge -> platform
    time.sleep(1)
```

`connect()` establishes the WebSocket; `bind()` registers the Thing with the
platform. `write_property()` reliably pushes the new value upward each tick.

### 5.7 Clean up

```python
thing.unbind()
thing.unregister()
```

The `with ThingWorxClient(...)` block then disconnects and tears down the SDK.

### 5.8 Run it

From the **repo root** (so the DLLs resolve), with the venv interpreter:

```powershell
# Windows
.\.venv\Scripts\python.exe examples\simple_thing.py
```

```bash
# Linux / macOS
./.venv/bin/python examples/simple_thing.py
```

Edit `PLATFORM_HOST`, `PLATFORM_PORT`, `APP_KEY`, and `THING_NAME` at the top of
the file for your environment first. Stop it with `Ctrl+C` — it unbinds and
exits cleanly.

---

## 6. Using it from your own project

Once installed, any solution just imports it:

```python
# my_agent.py
from thingworx import ThingWorxClient, Thing, BaseType

with ThingWorxClient(host="platform.example.com", port=443,
                     app_key="your-app-key") as client:
    client.set_self_signed_ok()        # dev servers only
    client.connect()
    thing = Thing(client, "MyEdgeThing")
    thing.register_property("Temperature", BaseType.NUMBER)
    thing.bind()
```

Declare the dependency in the downstream `pyproject.toml`:

```toml
[project]
dependencies = [
    "thingworx-python @ file:///C:/Dev/Python/thingworx-python",
    # or, once a wheel is published to your index:
    # "thingworx-python==1.0.0",
]
```

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `OSError: Failed to load ThingWorx C SDK library 'twCSdk.dll'` | The loader can't find the lib. Set `TWCSDK_LIB_PATH`, or run from the repo root. |
| `ImportError: DLL load failed while importing _bindings` | OpenSSL DLLs missing next to `twCSdk.dll`. Copy `libcrypto-3-x64.dll` + `libssl-3-x64.dll` into the same folder. |
| `connect()` hangs | TLS/cert mismatch. Use `set_self_signed_ok()` for dev TLS, or `encryption=False` for port `8016`. |
| Access violation right after creating a client | A `ThingWorxClient` wasn't kept alive. Assign it to a variable (or use `with`). |

More detail in [README.md](README.md#troubleshooting).
