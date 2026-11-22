#!/bin/sh
# TK 4K demo launcher (macOS). First time: right-click > Open (the file is unsigned).
# NOTE: the macOS wheel is built by CI (.github/workflows/wheels.yml); this launcher has not been run on a Mac yet.
cd "$(dirname "$0")" || exit 1
say() { printf '%s\n' "$*"; }
fail() { say ""; say "TK 4K could not start: $*"; say "Press Enter to close."; read _ignore; exit 1; }
PY=$(command -v python3) || fail "Python 3 not found. Install it from python.org, then run this again."
if ! "$PY" -c 'import tk4k' 2>/dev/null; then
  [ -x .venv/bin/python ] || "$PY" -m venv .venv || fail "could not create a virtual environment."
  WHEEL=$(ls dist/tk4k-*macosx*.whl 2>/dev/null | head -n 1)
  [ -n "$WHEEL" ] || fail "no macOS wheel in ./dist yet. Download the macOS wheel from the project's Releases page into ./dist."
  .venv/bin/python -m pip install --quiet "$WHEEL" pillow || fail "installing the wheel failed."
  PY=.venv/bin/python
fi
"$PY" examples/demo.py "$@" || fail "the demo exited with an error."
