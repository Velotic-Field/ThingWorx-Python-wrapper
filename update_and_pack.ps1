<#
.SYNOPSIS
  Update (rebuild) and pack the thingworx-python distribution archives.

.DESCRIPTION
  Refreshes the source distribution tarball and wheel in dist/ so they contain
  the latest source from the repository. Steps:
    1. Remove stale build/, dist/ and *.egg-info artifacts.
    2. Ensure packaging tooling (build, wheel) is available.
    3. Build the sdist (.tar.gz) and wheel (.whl).
    4. Print the contents and SHA-256 of each archive for verification.
    5. (Optional) Install the freshly built wheel into a throwaway venv and
       import `thingworx` to confirm the package is loadable.

  By default the script prefers the repo virtual-env interpreter
  (.venv\Scripts\python.exe) and falls back to "python" on PATH.

.PARAMETER Python
  Explicit Python interpreter to use. Overrides auto-detection.

.PARAMETER NoWheel
  Build only the source distribution (.tar.gz), skip the wheel.

.PARAMETER Verify
  After building, install the wheel into a temporary venv and import thingworx.

.EXAMPLE
  .\update_and_pack.ps1

.EXAMPLE
  .\update_and_pack.ps1 -Verify

.EXAMPLE
  .\update_and_pack.ps1 -Python C:\Python312\python.exe -NoWheel
#>
[CmdletBinding()]
param(
    [string]$Python,
    [switch]$NoWheel,
    [switch]$Verify
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

function Write-Step($msg) {
    Write-Host ""
    Write-Host "==> $msg" -ForegroundColor Cyan
}

# --- Resolve the Python interpreter -------------------------------------------
if (-not $Python) {
    $venvPy = Join-Path $projectRoot ".venv\Scripts\python.exe"
    if (Test-Path $venvPy) {
        $Python = $venvPy
    } else {
        $Python = "python"
    }
}
Write-Host "Using Python: $Python" -ForegroundColor DarkGray

# --- Clean --------------------------------------------------------------------
Write-Step "Cleaning stale build artifacts"
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue "$projectRoot\dist"
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue "$projectRoot\build"
Get-ChildItem -Path $projectRoot -Filter "*.egg-info" -Directory -ErrorAction SilentlyContinue |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

# --- Tooling ------------------------------------------------------------------
Write-Step "Ensuring packaging tooling is installed"
& $Python -m pip install --upgrade pip build wheel
if ($LASTEXITCODE -ne 0) { throw "Failed to install packaging tools." }

# --- Build --------------------------------------------------------------------
$buildArgs = @("-m", "build", "--sdist")
if (-not $NoWheel) { $buildArgs += "--wheel" }

Write-Step "Building distribution archives"
& $Python @buildArgs
if ($LASTEXITCODE -ne 0) { throw "Package build failed." }

# --- Report -------------------------------------------------------------------
Write-Step "Built archives"
Get-ChildItem "$projectRoot\dist" | ForEach-Object {
    $hash = (Get-FileHash $_.FullName -Algorithm SHA256).Hash
    Write-Host ("  {0}  ({1:N0} bytes)" -f $_.Name, $_.Length)
    Write-Host ("    sha256: {0}" -f $hash) -ForegroundColor DarkGray
}

# --- Verify (optional) --------------------------------------------------------
if ($Verify -and -not $NoWheel) {
    Write-Step "Verifying the wheel in a throwaway venv"
    $wheel = Get-ChildItem "$projectRoot\dist\*.whl" | Select-Object -First 1
    $tmpVenv = Join-Path $env:TEMP ("twx_verify_" + [System.Guid]::NewGuid().ToString("N"))
    try {
        & $Python -m venv $tmpVenv
        $vpy = Join-Path $tmpVenv "Scripts\python.exe"
        & $vpy -m pip install --quiet --upgrade pip
        & $vpy -m pip install --quiet $wheel.FullName
        & $vpy -c "import thingworx; print('thingworx', thingworx.__version__ if hasattr(thingworx,'__version__') else 'imported OK')"
        if ($LASTEXITCODE -ne 0) { throw "Import verification failed." }
        Write-Host "Verification passed." -ForegroundColor Green
    } finally {
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue $tmpVenv
    }
}

Write-Host ""
Write-Host "Update + pack complete. Latest archives are in dist/." -ForegroundColor Green
