#!/bin/sh
# Contributor build: compiles the native module into src/tk4k so you can run from the source tree.
#   sh scripts/build_dev.sh            (downloads SDL 3.4.8 on first run)
#   TK4K_SDL_DIR=/path/to/SDL sh scripts/build_dev.sh   (offline: use a local SDL source folder)
#   MINIMAL=1 sh scripts/build_dev.sh  (skip optional X11/Wayland extras if their dev packages are missing)
set -e
cd "$(dirname "$0")/.."
python3 -m pip install --quiet nanobind scikit-build-core pillow pytest
ARGS="-DCMAKE_BUILD_TYPE=Release"
[ -n "$TK4K_SDL_DIR" ] && ARGS="$ARGS -DTK4K_SDL_DIR=$TK4K_SDL_DIR"
[ -n "$MINIMAL" ] && ARGS="$ARGS -DTK4K_MINIMAL_PLATFORM=ON"
cmake -S . -B build $ARGS
cmake --build build -j"$(nproc 2>/dev/null || echo 2)"
rm -f src/tk4k/_core*.so src/tk4k/_core*.pyd
cp build/_core*.so src/tk4k/ 2>/dev/null || cp build/Release/_core*.pyd src/tk4k/
echo "Built. Try: PYTHONPATH=src python3 examples/hello.py"
