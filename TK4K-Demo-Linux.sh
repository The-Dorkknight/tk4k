#!/bin/sh
# TK 4K demo launcher (Linux). Double-click it and choose "Run", or run: sh TK4K-Demo-Linux.sh
# First run: makes a private ./.venv and installs the bundled wheel from ./dist. Nothing system-wide changes.
cd "$(dirname "$0")" || exit 1

say() { printf '%s\n' "$*"; }
pause() { say ""; say "Press Enter to close."; read _ignore; }
fail() { say ""; say "TK 4K could not start: $*"; pause; exit 1; }

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
[ -n "$PY" ] || fail "Python 3.9 or newer was not found. Install Python 3 and run this again."

# 1. Already installed somewhere? Use it.
if "$PY" -c 'import tk4k' 2>/dev/null; then RUN="$PY"; else
  # 2. Private virtual environment next to this script.
  if [ ! -x .venv/bin/python ]; then
    say "First run: setting up a private environment (about 2 MB, one time)..."
    "$PY" -m venv .venv 2>/dev/null || { rm -rf .venv; fail "Could not create a virtual environment. On Debian/Ubuntu/Mint run: sudo apt install python3-venv"; }
  fi
  WHEEL=$(ls dist/tk4k-*.whl 2>/dev/null | head -n 1)
  [ -n "$WHEEL" ] || fail "No wheel found in ./dist. Download a release, or build from source (see README)."
  if ! .venv/bin/python -c 'import tk4k' 2>/dev/null; then
    .venv/bin/python -m pip install --quiet --disable-pip-version-check "$WHEEL" pillow 2>&1 | tail -n 3
    .venv/bin/python -c 'import tk4k' 2>/dev/null || fail "Installing the wheel failed. This wheel is for 64-bit Linux and Python 3.12+; see README for other systems."
  fi
  RUN=.venv/bin/python
fi

if [ -z "$DISPLAY" ] && [ -z "$WAYLAND_DISPLAY" ] && [ "$SDL_VIDEODRIVER" != "dummy" ]; then
  fail "No display found (are you in a plain terminal or over SSH?)."
fi
"$RUN" examples/demo.py "$@" || fail "the demo exited with an error (see the messages above)."
