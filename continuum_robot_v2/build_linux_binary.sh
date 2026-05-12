#!/usr/bin/env bash
# Optional: build a single-folder Linux executable using PyInstaller.
# Build this on the same target architecture you will run on:
# - Build on Raspberry Pi for Raspberry Pi ARM.
# - Build on Ubuntu PC for Ubuntu x86_64.

set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install PySide6 pyserial pyinstaller

pyinstaller \
    --noconfirm \
    --clean \
    --windowed \
    --name "ContinuumRobotV2" \
    --add-data "assets:assets" \
    run_gui.py

echo "Binary build created at: $APP_DIR/dist/ContinuumRobotV2/ContinuumRobotV2"
echo "Run it with: $APP_DIR/dist/ContinuumRobotV2/ContinuumRobotV2"
