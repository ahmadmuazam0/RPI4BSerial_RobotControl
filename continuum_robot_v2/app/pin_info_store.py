"""
pin_info_store.py

Persistent storage for operator-editable robot pin assignments.

The GUI keeps this small JSON file outside the source tree so the user's pin
labels survive project ZIP updates, launcher updates, and future application
builds.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


CONFIG_DIR = Path.home() / ".continuum_robot_v2_gui"
PIN_INFO_FILE = CONFIG_DIR / "pin_assignments.json"


DEFAULT_PIN_ASSIGNMENTS: list[dict[str, str]] = [
    {"pin": "PB15", "name": "Stage 1 Button"},
    {"pin": "PB14", "name": "Stage 2 Button"},
    {"pin": "PA6", "name": "Joystick Axis 1"},
    {"pin": "PA7", "name": "Joystick Axis 2"},
    {"pin": "PB0", "name": "Joystick Axis 3"},
    {"pin": "PB1", "name": "Joystick Axis 4"},
    {"pin": "I2C1", "name": "PCA9685 Servo Bus"},
    {"pin": "USART2", "name": "GUI Serial Link"},
]


@dataclass
class PinInfoSettings:
    """
    Persisted Robot Info panel settings.

    show_panel:
        Whether the Robot Info panel is visible in the System Rail.
    pins:
        List of {"pin": "...", "name": "..."} dictionaries.
    """

    show_panel: bool = True
    pins: list[dict[str, str]] = field(default_factory=lambda: list(DEFAULT_PIN_ASSIGNMENTS))


def _clean_pin_list(value: Any) -> list[dict[str, str]]:
    """
    Convert decoded JSON into a clean list of pin/name dictionaries.
    """
    if not isinstance(value, list):
        return list(DEFAULT_PIN_ASSIGNMENTS)

    cleaned: list[dict[str, str]] = []
    for item in value:
        if not isinstance(item, dict):
            continue

        pin = str(item.get("pin", "")).strip()
        name = str(item.get("name", "")).strip()

        # Keep only rows with at least one visible field so blank editor rows do
        # not clutter the System Rail after saving.
        if pin or name:
            cleaned.append({"pin": pin, "name": name})

    return cleaned


def load_pin_info_settings() -> PinInfoSettings:
    """
    Load Robot Info panel settings from the user's home folder.

    If the file does not exist yet, defaults are returned but not written until
    the user presses Save in the editor.
    """
    if not PIN_INFO_FILE.exists():
        return PinInfoSettings()

    try:
        raw = json.loads(PIN_INFO_FILE.read_text(encoding="utf-8"))
    except Exception:
        return PinInfoSettings()

    if not isinstance(raw, dict):
        return PinInfoSettings()

    return PinInfoSettings(
        show_panel=bool(raw.get("show_panel", True)),
        pins=_clean_pin_list(raw.get("pins", DEFAULT_PIN_ASSIGNMENTS)),
    )


def save_pin_info_settings(settings: PinInfoSettings) -> None:
    """
    Save Robot Info panel settings to the user's home folder.
    """
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    payload = {
        "show_panel": bool(settings.show_panel),
        "pins": _clean_pin_list(settings.pins),
    }

    PIN_INFO_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
