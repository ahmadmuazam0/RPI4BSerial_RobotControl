"""
workspace_limits_store.py

Persistent storage for operator-configurable Tip Target absolute PWM axis limits.

The GUI keeps the canvas normalized internally, then maps normalized X/Y/Z into
absolute PWM pulse ranges. These are not canvas scaling values. They control the
axis-level PWM values used by the preview solver.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


SETTINGS_DIR = Path.home() / ".continuum_robot_v2_gui"
SETTINGS_FILE = SETTINGS_DIR / "workspace_limits.json"
SCHEMA_VERSION = 4


@dataclass
class WorkspaceLimits:
    """
    Operator-configurable absolute PWM pulse ranges in microseconds.

    x_min/x_max:
        Absolute X-axis PWM values used when X is at -1.0/+1.0.
    y_min/y_max:
        Absolute Y-axis PWM values used when Y is at -1.0/+1.0.
    z_min/z_max:
        Absolute Z-axis PWM values used when Z is at 0.0/1.0.
    enforce_limits:
        True means configured limits are a safety deadlock for outgoing PWM.
        False allows free movement testing while still using global servo bounds.

    The solver converts these axis PWM values into final actuator pulse_us and
    clamps the final outgoing values according to enforce_limits.
    """

    x_min: float = 1000.0
    x_max: float = 2000.0
    y_min: float = 1000.0
    y_max: float = 2000.0
    z_min: float = 1000.0
    z_max: float = 2000.0
    enforce_limits: bool = True

    def normalized(self) -> "WorkspaceLimits":
        """
        Return a valid copy where every min is lower than its matching max.
        """
        data = WorkspaceLimits(
            x_min=float(self.x_min),
            x_max=float(self.x_max),
            y_min=float(self.y_min),
            y_max=float(self.y_max),
            z_min=float(self.z_min),
            z_max=float(self.z_max),
            enforce_limits=bool(self.enforce_limits),
        )

        defaults = WorkspaceLimits()
        if data.x_min >= data.x_max:
            data.x_min, data.x_max = defaults.x_min, defaults.x_max
        if data.y_min >= data.y_max:
            data.y_min, data.y_max = defaults.y_min, defaults.y_max
        if data.z_min >= data.z_max:
            data.z_min, data.z_max = defaults.z_min, defaults.z_max

        return data


def load_workspace_limits() -> WorkspaceLimits:
    """
    Load saved PWM axis limits from the user's home folder.

    Older versions of this file stored display-scaling values or PWM offsets.
    If the schema is missing, defaults are used so the absolute PWM-limit
    meaning is not confused with older formats.
    """
    if not SETTINGS_FILE.exists():
        return WorkspaceLimits()

    try:
        raw: dict[str, Any] = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return WorkspaceLimits()

    if not isinstance(raw, dict):
        return WorkspaceLimits()

    if int(raw.get("schema_version", 0) or 0) != SCHEMA_VERSION:
        return WorkspaceLimits()

    return WorkspaceLimits(
        x_min=float(raw.get("x_min", 1000.0)),
        x_max=float(raw.get("x_max", 2000.0)),
        y_min=float(raw.get("y_min", 1000.0)),
        y_max=float(raw.get("y_max", 2000.0)),
        z_min=float(raw.get("z_min", 1000.0)),
        z_max=float(raw.get("z_max", 2000.0)),
        enforce_limits=bool(raw.get("enforce_limits", True)),
    ).normalized()


def save_workspace_limits(limits: WorkspaceLimits) -> None:
    """
    Save PWM axis limits into the user's home folder.
    """
    SETTINGS_DIR.mkdir(parents=True, exist_ok=True)
    clean = limits.normalized()
    payload = asdict(clean)
    payload["schema_version"] = SCHEMA_VERSION
    SETTINGS_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
