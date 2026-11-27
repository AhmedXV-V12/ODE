#!/usr/bin/env bash
# Build a program made with ODE into one Linux ELF file with Nuitka.
#
#   bash tools/build-elf.sh path/to/app.py [name]
#
# Result: build/<name>.bin - a single executable that carries Python,
# pygame, ODE.py, the fonts, the mouse pointer and the themes. Copy it to
# any x86-64 Linux with a graphical session and run it.
#
# Needs: python3 with pygame + nuitka + zstandard (pip install -r
# requirements-build.txt), gcc and patchelf (apt install gcc patchelf).
# PYTHON=/path/to/python picks the interpreter, OUT_DIR the output folder.
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "usage: $0 path/to/app.py [name]" >&2
    exit 1
fi
APP="$(realpath "$1")"
NAME="${2:-$(basename "${APP%.py}")}"
ODE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${OUT_DIR:-$(pwd)/build}"
PY="${PYTHON:-python3}"

DATA=()
for d in fonts mouse themes; do
    [ -d "$ODE_DIR/$d" ] && DATA+=("--include-data-dir=$ODE_DIR/$d=$d")
done
# extra folders of your own program (images, sounds...): EXTRA_DATA="assets sounds"
for d in ${EXTRA_DATA:-}; do
    DATA+=("--include-data-dir=$(dirname "$APP")/$d=$d")
done

PYTHONPATH="$ODE_DIR${PYTHONPATH:+:$PYTHONPATH}" "$PY" -m nuitka \
    --onefile \
    --assume-yes-for-downloads \
    --include-module=ODE \
    "${DATA[@]}" \
    --output-dir="$OUT" \
    --output-filename="$NAME.bin" \
    --remove-output \
    "$APP"

echo "built: $OUT/$NAME.bin"
