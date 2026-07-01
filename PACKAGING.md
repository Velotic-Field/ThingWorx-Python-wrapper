# Packaging thingworx-python

This repository produces standard Python distribution archives for the `thingworx-python` wrapper.
The generated artifacts live in `dist/`, including the source distribution tarball and a wheel.

## Build the package

From the repository root, run the helper script for your platform:

PowerShell (Windows):

```powershell
.\pack.ps1
```

Bash / Linux / macOS:

```bash
./pack.sh
```

By default, the scripts build both:

- `dist/thingworx_python-<version>.tar.gz`
- `dist/thingworx_python-<version>-py3-none-any.whl`

### Options

- `pack.ps1 -Clean` / `./pack.sh --clean`
  - removes existing `dist/` and `build/` artifacts before packaging.
- `pack.ps1 -NoWheel` / `./pack.sh --no-wheel`
  - builds only the source distribution archive.
- `pack.ps1 -Python python3.12` / `./pack.sh --python python3.12`
  - uses a specific Python interpreter.

## Install the packaged library

After building, install the archive from `dist/`.

### Install from the source distribution

```bash
python -m pip install dist/thingworx_python-1.0.0.tar.gz
```

### Install from the wheel

```bash
python -m pip install dist/thingworx_python-1.0.0-py3-none-any.whl
```

## Use the library in Python

Once installed, import `thingworx` like any other package:

```python
from thingworx import (
    ThingWorxClient,
    Thing,
    DataShape,
    InfoTable,
    BaseType,
)

with ThingWorxClient(
    host="platform.example.com",
    port=443,
    app_key="your-app-key",
) as client:
    client.set_self_signed_ok()
    client.connect()

    thing = Thing(client, "MyEdgeThing")
    thing.register_property("Temperature", BaseType.NUMBER)
    thing.bind()
```

## Native SDK runtime dependency

The wrapper does not ship the ThingWorx native SDK library by default.
At runtime, `thingworx._bindings.loader` looks for the native library in this order:

1. `TWCSDK_LIB_PATH`
2. current working directory
3. `thingworx/_bindings/` package directory
4. OS loader search paths (`PATH`, `LD_LIBRARY_PATH`, `DYLD_LIBRARY_PATH`)

Set the environment variable to the directory containing `twCSdk.dll` (Windows) or `libtwCSdk.so` / `libtwCSdk.dylib` (Linux/macOS):

PowerShell:

```powershell
$env:TWCSDK_LIB_PATH = "C:\path\to\sdk"
```

Bash:

```bash
export TWCSDK_LIB_PATH=/opt/twx/sdk
```

If you need an air-gapped wheel that includes the native SDK, add the native library file to `thingworx/_bindings/` and enable the package-data configuration in `pyproject.toml` and `MANIFEST.in`.
