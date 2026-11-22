#!/bin/sh
# TK 4K porting tool (macOS). Double-click it (first time: right-click > Open, it is unsigned), then drag a tkinter .py file onto the window.
# Or: sh TK4K-Port-Mac.command my_app.py      (a folder works too; add --check to only grade)
# Uses the same private ./.venv as the demo launcher. Nothing system-wide changes.
cd "$(dirname "$0")" || exit 1
HERE=$(pwd)
say() { printf '%s\n' "$*"; }
pause() { say ""; say "Press Enter to close."; read _ignore; }
fail() { say ""; say "TK 4K port could not start: $*"; pause; exit 1; }

# a file dragged onto the script arrives as an argument; make it absolute before we leave this folder
ARGS=""
for a in "$@"; do
  case "$a" in -*) ARGS="$ARGS $a" ;; *) [ -e "$a" ] && a=$(cd "$(dirname "$a")" && pwd)/$(basename "$a"); ARGS="$ARGS $a" ;; esac
done

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
[ -n "$PY" ] || fail "Python 3.9 or newer was not found. Install Python 3 and run this again."

if [ ! -x .venv/bin/python ]; then
  say "First run: setting up a private environment (one time)..."
  "$PY" -m venv .venv 2>/dev/null || { rm -rf .venv; fail "Could not create a virtual environment. On Debian/Ubuntu/Mint run: sudo apt install python3-venv"; }
fi
if ! .venv/bin/python -c 'import tk4k, libcst' 2>/dev/null; then
  WHEEL=$(ls dist/tk4k-*.whl 2>/dev/null | head -n 1)
  [ -n "$WHEEL" ] || fail "No wheel found in ./dist. Download a release, or build from source (see README)."
  say "Installing TK 4K, LibCST and segno (QR codes) into ./.venv ..."
  .venv/bin/python -m pip install --quiet --disable-pip-version-check "$WHEEL" libcst segno 2>&1 | tail -n 3
  .venv/bin/python -c 'import tk4k, libcst' 2>/dev/null || fail "Installing failed (no internet? this wheel is for a Linux wheel; build from source on macOS, see README)."
fi
# the translator needs no screen; run it where the file lives so the results appear next to it
# shellcheck disable=SC2086
.venv/bin/python -m tk4k.port $ARGS
code=$?
say ""
[ "$code" -eq 0 ] && say "Done." || say "Finished with status $code (1 = placeholders to look at, 2 = a file failed). Read the messages above."
pause
exit "$code"
