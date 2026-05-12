#!/usr/bin/env bash
# Install a desktop/application-menu launcher for Continuum Robot V2 GUI.
# Run this once from inside the continuum_robot_v2_gui folder:
#   ./install_desktop_launcher.sh

set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_NAME="Continuum Robot V2"
DESKTOP_ID="continuum-robot-v2.desktop"
DESKTOP_FILE="$HOME/.local/share/applications/$DESKTOP_ID"
DESKTOP_COPY="$HOME/Desktop/$DESKTOP_ID"
EXEC_PATH="$APP_DIR/launch_gui.sh"
ICON_PATH="$APP_DIR/assets/continuum_robot_v2.svg"

mkdir -p "$HOME/.local/share/applications"

cat > "$DESKTOP_FILE" <<EOF_DESKTOP
[Desktop Entry]
Type=Application
Version=1.0
Name=$APP_NAME
Comment=Continuum Robot V2 Operator Console
Exec=$EXEC_PATH
Icon=$ICON_PATH
Terminal=false
Categories=Development;Engineering;Utility;
StartupNotify=true
EOF_DESKTOP

chmod +x "$DESKTOP_FILE"
chmod +x "$EXEC_PATH"

# Put a copy on the Desktop when the Desktop folder exists.
if [ -d "$HOME/Desktop" ]; then
    cp "$DESKTOP_FILE" "$DESKTOP_COPY"
    chmod +x "$DESKTOP_COPY"

    # On GNOME/Ubuntu, this marks the launcher as trusted when supported.
    if command -v gio >/dev/null 2>&1; then
        gio set "$DESKTOP_COPY" metadata::trusted true >/dev/null 2>&1 || true
    fi
fi

# Refresh application database when available.
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi

echo "Installed: $DESKTOP_FILE"
if [ -f "$DESKTOP_COPY" ]; then
    echo "Desktop icon: $DESKTOP_COPY"
fi
echo "You can now launch '$APP_NAME' from the app menu or desktop icon."
