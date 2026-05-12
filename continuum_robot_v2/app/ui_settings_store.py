"""
ui_settings_store.py

Persistent storage for GUI-only operator preferences.

These settings are intentionally stored outside the source tree so replacing the
project folder does not erase the user's preferred theme or panel visibility.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


CONFIG_DIR = Path.home() / ".continuum_robot_v2_gui"
UI_SETTINGS_FILE = CONFIG_DIR / "ui_settings.json"


@dataclass
class UISettings:
    """
    GUI-only settings.

    theme:
        The selected visual theme name.
    show_log_console:
        Whether the bottom debug/log console is visible.
    """

    theme: str = "Dark Pro"
    show_log_console: bool = True


def load_ui_settings() -> UISettings:
    """
    Load saved GUI settings from the user's home folder.
    """
    if not UI_SETTINGS_FILE.exists():
        return UISettings()

    try:
        raw: dict[str, Any] = json.loads(UI_SETTINGS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return UISettings()

    if not isinstance(raw, dict):
        return UISettings()

    return UISettings(
        theme=str(raw.get("theme", "Dark Pro")),
        show_log_console=bool(raw.get("show_log_console", True)),
    )


def save_ui_settings(settings: UISettings) -> None:
    """
    Save GUI settings to the user's home folder.
    """
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    UI_SETTINGS_FILE.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
