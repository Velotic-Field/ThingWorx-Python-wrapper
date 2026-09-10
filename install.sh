#!/usr/bin/env bash
# ----------------------------------------------------------------------
# Installs the thingworx-python wrapper into a target Python environment.
#
# Usage:
#   ./install.sh [options]
#
# Options:
#   --venv PATH        Create / reuse virtualenv at PATH
#   --editable         pip install -e .  (developer mode)
#   --extras LIST      Comma-separated extras: dev,ml,opc
#   --lib-path DIR     Directory containing libtwCSdk.so (sets TWCSDK_LIB_PATH
#                      in your shell profile)
#   --python BIN       Python interpreter to use (default: python3)
#   -h | --help        Show this help
#
# Examples:
#   ./install.sh
#   ./install.sh --venv .venv --editable --extras dev,ml \
#                --lib-path /opt/twx/sdk
# ----------------------------------------------------------------------
set -euo pipefail

VENV=""
EDITABLE=0
EXTRAS=""
LIB_PATH=""
PYTHON="python3"

print_help() {
    sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --venv)     VENV="$2";     shift 2 ;;
        --editable) EDITABLE=1;    shift   ;;
        --extras)   EXTRAS="$2";   shift 2 ;;
        --lib-path) LIB_PATH="$2"; shift 2 ;;
        --python)   PYTHON="$2";   shift 2 ;;
        -h|--help)  print_help; exit 0 ;;
        *) echo "Unknown argument: $1" >&2; print_help; exit 1 ;;
    esac
done

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

step() { printf '\n\033[36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[33m[warn] %s\033[0m\n' "$*" >&2; }

# ----------------------------------------------------------------------
# 1. Resolve interpreter
# ----------------------------------------------------------------------
if [[ -n "$VENV" ]]; then
    if [[ ! -d "$VENV" ]]; then
        step "Creating virtual environment at '$VENV'"
        "$PYTHON" -m venv "$VENV"
    else
        step "Reusing virtual environment at '$VENV'"
    fi
    PY="$VENV/bin/python"
    [[ -x "$PY" ]] || { echo "python not found in venv: $PY" >&2; exit 1; }
else
    PY="$(command -v "$PYTHON")"
    step "Using interpreter: $PY"
fi

# ----------------------------------------------------------------------
# 2. Build tooling
# ----------------------------------------------------------------------
step "Upgrading pip / setuptools / wheel"
"$PY" -m pip install --upgrade pip setuptools wheel

# ----------------------------------------------------------------------
# 3. Install thingworx-python
# ----------------------------------------------------------------------
SPEC="$PROJECT_ROOT"
if [[ -n "$EXTRAS" ]]; then
    SPEC="${PROJECT_ROOT}[${EXTRAS}]"
fi

if [[ "$EDITABLE" -eq 1 ]]; then
    step "Installing (editable) $SPEC"
    "$PY" -m pip install -e "$SPEC"
else
    step "Installing $SPEC"
    "$PY" -m pip install "$SPEC"
fi

# ----------------------------------------------------------------------
# 4. Configure TWCSDK_LIB_PATH (optional)
# ----------------------------------------------------------------------
if [[ -n "$LIB_PATH" ]]; then
    ABS="$(cd "$LIB_PATH" && pwd)"
    if [[ ! -f "$ABS/libtwCSdk.so" && ! -f "$ABS/libtwCSdk.dylib" ]]; then
        warn "No libtwCSdk.{so,dylib} found at $ABS -- setting TWCSDK_LIB_PATH anyway."
    fi

    PROFILE="${HOME}/.bashrc"
    [[ "${SHELL:-}" == */zsh ]] && PROFILE="${HOME}/.zshrc"

    LINE="export TWCSDK_LIB_PATH=\"$ABS\""
    if grep -qsF "TWCSDK_LIB_PATH" "$PROFILE" 2>/dev/null; then
        warn "$PROFILE already contains TWCSDK_LIB_PATH; not modified."
    else
        step "Appending TWCSDK_LIB_PATH to $PROFILE"
        printf '\n# thingworx-python: native SDK location\n%s\n' "$LINE" >> "$PROFILE"
    fi
    export TWCSDK_LIB_PATH="$ABS"
fi

# ----------------------------------------------------------------------
# 5. Smoke test
# ----------------------------------------------------------------------
step "Smoke test"
"$PY" -c "import thingworx; print('thingworx', thingworx.__version__, 'OK')"

echo
echo -e "\033[32mInstallation complete.\033[0m"
[[ -n "$VENV" ]] && echo "Activate with:  source $VENV/bin/activate"
if [[ -z "$LIB_PATH" ]]; then
    echo
    echo -e "\033[33mReminder:\033[0m set TWCSDK_LIB_PATH to the directory containing libtwCSdk.so"
    echo "  e.g.  export TWCSDK_LIB_PATH=/opt/twx/sdk"
fi
