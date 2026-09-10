<#
.SYNOPSIS
  Installs the thingworx-python wrapper into a target Python environment.

.DESCRIPTION
  Builds (or reuses) a wheel for thingworx-python and installs it via pip.
  Optionally creates a fresh virtual environment, installs extras, and
  configures the TWCSDK_LIB_PATH environment variable so the loader can
  find twCSdk.dll at runtime.

.PARAMETER Venv
  Path to a virtual environment to create (or reuse). If omitted, the
  package is installed into the currently active Python.

.PARAMETER Editable
  Install in editable mode (pip install -e .). Useful when developing
  the wrapper itself.

.PARAMETER Extras
  Comma-separated list of optional dependency groups to install
  (dev, ml, opc). Example:  -Extras dev,ml

.PARAMETER LibPath
  Directory containing twCSdk.dll. If provided, the script sets the
  user-level TWCSDK_LIB_PATH environment variable so future processes
  can locate the SDK.

.PARAMETER Python
  Python interpreter to use for venv creation. Defaults to "python".

.EXAMPLE
  # System-wide install into current Python
  .\install.ps1

.EXAMPLE
  # Fresh venv, editable, with dev + ML extras, configure DLL path
  .\install.ps1 -Venv .venv -Editable -Extras dev,ml -LibPath C:\sdk\build
#>

[CmdletBinding()]
param(
    [string]$Venv,
    [switch]$Editable,
    [string[]]$Extras,
    [string]$LibPath,
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

function Write-Step($msg) {
    Write-Host ""
    Write-Host "==> $msg" -ForegroundColor Cyan
}

# ----------------------------------------------------------------------
# 1. Resolve the Python interpreter
# ----------------------------------------------------------------------
if ($Venv) {
    $venvPath = Resolve-Path -ErrorAction SilentlyContinue $Venv
    if (-not $venvPath) {
        Write-Step "Creating virtual environment at '$Venv'"
        & $Python -m venv $Venv
        if ($LASTEXITCODE -ne 0) { throw "venv creation failed" }
        $venvPath = Resolve-Path $Venv
    } else {
        Write-Step "Reusing virtual environment at '$venvPath'"
    }
    $py = Join-Path $venvPath "Scripts\python.exe"
    if (-not (Test-Path $py)) { throw "Could not find python.exe in venv: $py" }
} else {
    $py = (Get-Command $Python -ErrorAction Stop).Source
    Write-Step "Using interpreter: $py"
}

# ----------------------------------------------------------------------
# 2. Upgrade build tooling
# ----------------------------------------------------------------------
Write-Step "Upgrading pip / setuptools / wheel"
& $py -m pip install --upgrade pip setuptools wheel
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }

# ----------------------------------------------------------------------
# 3. Install thingworx-python
# ----------------------------------------------------------------------
$spec = $projectRoot
if ($Extras -and $Extras.Count -gt 0) {
    $extraList = ($Extras -join ",")
    $spec = "$projectRoot[$extraList]"
}

if ($Editable) {
    Write-Step "Installing (editable) $spec"
    & $py -m pip install -e $spec
} else {
    Write-Step "Installing $spec"
    & $py -m pip install $spec
}
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

# ----------------------------------------------------------------------
# 4. Configure TWCSDK_LIB_PATH (optional)
# ----------------------------------------------------------------------
if ($LibPath) {
    $abs = Resolve-Path -ErrorAction Stop $LibPath
    $dll = Join-Path $abs "twCSdk.dll"
    if (-not (Test-Path $dll)) {
        Write-Warning "twCSdk.dll not found at $dll -- setting TWCSDK_LIB_PATH anyway."
    }
    Write-Step "Setting user-level TWCSDK_LIB_PATH = $abs"
    [System.Environment]::SetEnvironmentVariable("TWCSDK_LIB_PATH", "$abs", "User")
    $env:TWCSDK_LIB_PATH = "$abs"
}

# ----------------------------------------------------------------------
# 5. Smoke test
# ----------------------------------------------------------------------
Write-Step "Smoke test"
& $py -c "import thingworx; print('thingworx', thingworx.__version__, 'OK')"
if ($LASTEXITCODE -ne 0) { throw "Import failed" }

Write-Host ""
Write-Host "Installation complete." -ForegroundColor Green
if ($Venv) {
    Write-Host "Activate with:  $Venv\Scripts\Activate.ps1"
}
if (-not $LibPath) {
    Write-Host ""
    Write-Host "Reminder: set TWCSDK_LIB_PATH to the directory containing twCSdk.dll" -ForegroundColor Yellow
    Write-Host "  e.g.  `$env:TWCSDK_LIB_PATH = 'C:\path\to\sdk'"
}
