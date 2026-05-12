#!/usr/bin/env bash
# Continuum Robot V2 GUI launcher.
# This script is used by the desktop icon and can also be run manually.

set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

# Create a local virtual environment if it does not already exist.
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

# Activate the project-local environment.
# shellcheck disable=SC1091
source .venv/bin/activate

# Install runtime dependencies only when they are missing.
python - <<'PY' || {
import importlib.util
missing = []
for module in ("PySide6", "serial"):
    if importlib.util.find_spec(module) is None:
        missing.append(module)
if missing:
    raise SystemExit(1)
PY
    python -m pip install --upgrade pip
    python -m pip install PySide6 pyserial
}

# Start the GUI from the project root.
exec python run_gui.py
