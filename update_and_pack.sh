#!/usr/bin/env bash
# ----------------------------------------------------------------------
# Update (rebuild) and pack the thingworx-python distribution archives.
#
# Refreshes the source distribution tarball and wheel in dist/ so they
# contain the latest source from the repository.
#
# Steps:
#   1. Remove stale build/, dist/ and *.egg-info artifacts.
#   2. Ensure packaging tooling (build, wheel) is available.
#   3. Build the sdist (.tar.gz) and wheel (.whl).
#   4. Print the contents and SHA-256 of each archive for verification.
#   5. (--verify) Install the wheel into a throwaway venv and import it.
#
# Usage:
#   ./update_and_pack.sh [--python PYTHON] [--no-wheel] [--verify]
#
# Examples:
#   ./update_and_pack.sh
#   ./update_and_pack.sh --verify
#   ./update_and_pack.sh --python python3.12 --no-wheel
# ----------------------------------------------------------------------
set -euo pipefail

PYTHON=""
NOWHEEL=0
VERIFY=0

print_help() { sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'; }

while [[ $# -gt 0 ]]; do
    case "$1" in
        --python)   PYTHON="$2"; shift 2 ;;
        --no-wheel) NOWHEEL=1; shift ;;
        --verify)   VERIFY=1; shift ;;
        -h|--help)  print_help; exit 0 ;;
        *) echo "Unknown argument: $1" >&2; print_help; exit 1 ;;
    esac
done

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

step() { printf '\n\033[36m==> %s\033[0m\n' "$*"; }

# --- Resolve the Python interpreter -----------------------------------------
if [[ -z "$PYTHON" ]]; then
    if [[ -x "$PROJECT_ROOT/.venv/bin/python" ]]; then
        PYTHON="$PROJECT_ROOT/.venv/bin/python"
    elif [[ -x "$PROJECT_ROOT/.venv/Scripts/python.exe" ]]; then
        PYTHON="$PROJECT_ROOT/.venv/Scripts/python.exe"
    else
        PYTHON="python3"
    fi
fi
printf '\033[90mUsing Python: %s\033[0m\n' "$PYTHON"

# --- Clean ------------------------------------------------------------------
step "Cleaning stale build artifacts"
rm -rf dist build
find . -maxdepth 1 -name "*.egg-info" -type d -exec rm -rf {} +

# --- Tooling ----------------------------------------------------------------
step "Ensuring packaging tooling is installed"
"$PYTHON" -m pip install --upgrade pip build wheel

# --- Build ------------------------------------------------------------------
step "Building distribution archives"
if [[ $NOWHEEL -eq 1 ]]; then
    "$PYTHON" -m build --sdist
else
    "$PYTHON" -m build --sdist --wheel
fi

# --- Report -----------------------------------------------------------------
step "Built archives"
for f in dist/*; do
    size=$(wc -c < "$f" | tr -d ' ')
    if command -v sha256sum >/dev/null 2>&1; then
        sum=$(sha256sum "$f" | awk '{print $1}')
    else
        sum=$(shasum -a 256 "$f" | awk '{print $1}')
    fi
    printf '  %s  (%s bytes)\n' "$(basename "$f")" "$size"
    printf '\033[90m    sha256: %s\033[0m\n' "$sum"
done

# --- Verify (optional) ------------------------------------------------------
if [[ $VERIFY -eq 1 && $NOWHEEL -eq 0 ]]; then
    step "Verifying the wheel in a throwaway venv"
    wheel=$(ls dist/*.whl | head -n 1)
    tmpvenv="$(mktemp -d)/twx_verify"
    trap 'rm -rf "$(dirname "$tmpvenv")"' EXIT
    "$PYTHON" -m venv "$tmpvenv"
    vpy="$tmpvenv/bin/python"
    "$vpy" -m pip install --quiet --upgrade pip
    "$vpy" -m pip install --quiet "$wheel"
    "$vpy" -c "import thingworx; print('thingworx', getattr(thingworx,'__version__','imported OK'))"
    printf '\033[32mVerification passed.\033[0m\n'
fi

echo
printf '\033[32mUpdate + pack complete. Latest archives are in dist/.\033[0m\n'
