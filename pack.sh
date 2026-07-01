#!/usr/bin/env bash
# ----------------------------------------------------------------------
# Build the thingworx-python distribution archives (sdist + wheel).
#
# Usage:
#   ./pack.sh [--clean] [--no-wheel] [--python PYTHON]
#
# Examples:
#   ./pack.sh
#   ./pack.sh --clean
#   ./pack.sh --no-wheel --python python3.12
# ----------------------------------------------------------------------
set -euo pipefail

CLEAN=0
NOWHEEL=0
PYTHON=python3

print_help() {
    sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --clean) CLEAN=1; shift ;; 
        --no-wheel) NOWHEEL=1; shift ;; 
        --python) PYTHON="$2"; shift 2 ;; 
        -h|--help) print_help; exit 0 ;; 
        *) echo "Unknown argument: $1" >&2; print_help; exit 1 ;;
    esac
 done

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

step() { printf '\n\033[36m==> %s\033[0m\n' "$*"; }

if [[ $CLEAN -eq 1 ]]; then
    step "Cleaning existing build artifacts"
    rm -rf dist/* build/*
fi

step "Upgrading build tooling"
"$PYTHON" -m pip install --upgrade pip setuptools wheel build

step "Building distribution archives"
if [[ $NOWHEEL -eq 1 ]]; then
    "$PYTHON" -m build --sdist
else
    "$PYTHON" -m build --sdist --wheel
fi

step "Built archives"
ls -1 dist

echo
printf '\033[32mPackaging complete. Use the resulting files in dist/ to install the library.\033[0m\n'
