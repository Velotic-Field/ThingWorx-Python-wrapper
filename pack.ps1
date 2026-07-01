<#
.SYNOPSIS
  Build the thingworx-python distribution archives (sdist + wheel).

.DESCRIPTION
  Creates the Python package archives in dist/ from the current repository root.
  By default this script builds both the source distribution and a wheel.

.PARAMETER Clean
  Delete any existing dist/ and build/ artifacts before packaging.

.PARAMETER NoWheel
  Build only the source distribution (.tar.gz).

.PARAMETER Python
  The Python interpreter to use. Defaults to "python".

.EXAMPLE
  .\pack.ps1

.EXAMPLE
  .\pack.ps1 -Clean

.EXAMPLE
  .\pack.ps1 -NoWheel
#>
[CmdletBinding()]
param(
    [switch]$Clean,
    [switch]$NoWheel,
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

function Write-Step($msg) {
    Write-Host ""
    Write-Host "==> $msg" -ForegroundColor Cyan
}

if ($Clean) {
    Write-Step "Cleaning existing build artifacts"
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue "$projectRoot\dist\*"
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue "$projectRoot\build\*"
}

Write-Step "Upgrading build tooling"
& $Python -m pip install --upgrade pip setuptools wheel build
if ($LASTEXITCODE -ne 0) { throw "Failed to install packaging tools." }

$buildArgs = @("-m", "build", "--sdist")
if (-not $NoWheel) {
    $buildArgs += "--wheel"
}

Write-Step "Building distribution archives"
& $Python @buildArgs
if ($LASTEXITCODE -ne 0) { throw "Package build failed." }

Write-Step "Built archives"
Get-ChildItem "$projectRoot\dist" | Select-Object Name, Length | Format-Table -AutoSize

Write-Host "" -ForegroundColor Green
Write-Host "Packaging complete. Use the resulting files in dist/ to install the library." -ForegroundColor Green
