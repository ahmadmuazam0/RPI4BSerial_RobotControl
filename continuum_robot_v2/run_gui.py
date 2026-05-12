#!/usr/bin/env python3
"""
run_gui.py

Entry point for the Continuum Robot V2 desktop operator console.

This file intentionally stays small:
- verifies that required project files are present
- verifies import availability
- starts the PySide6 application
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


REQUIRED_FILES = [
    "app/__init__.py",
    "app/main.py",
    "app/config.py",
    "app/protocol.py",
    "app/transport.py",
    "app/solver.py",
    "app/widgets.py",
    "app/pin_info_store.py",
    "app/workspace_limits_store.py",
    "app/ui_settings_store.py",
    "app/panels/__init__.py",
    "app/panels/connection_dialog.py",
    "app/panels/system_rail.py",
    "app/panels/tip_target_tab.py",
    "app/panels/pwm_tab.py",
    "app/panels/log_console.py",
    "app/panels/menu_drawer.py",
    "app/panels/pin_info_dialog.py",
    "app/panels/workspace_limits_dialog.py",
]


def self_check_files() -> None:
    """
    Verify that the expected modular project files exist.

    This catches copy/paste or folder mistakes before the GUI starts.
    """
    root = Path(__file__).resolve().parent
    missing = [name for name in REQUIRED_FILES if not (root / name).exists()]

    if missing:
        print("ERROR: Project is incomplete. Missing files:")
        for name in missing:
            print(f"  - {name}")
        sys.exit(1)


def self_check_imports() -> None:
    """
    Verify that the required Python packages are importable.

    PySide6 is required for the GUI.
    pyserial is required for serial communication.
    """
    required_modules = [
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        "serial",
        "serial.tools.list_ports",
    ]

    failed = []
    for module_name in required_modules:
        try:
            importlib.import_module(module_name)
        except Exception as exc:
            failed.append((module_name, str(exc)))

    if failed:
        print("ERROR: Required Python modules are not installed:")
        for module_name, reason in failed:
            print(f"  - {module_name}: {reason}")
        print("")
        print("Install dependencies with:")
        print("  pip install PySide6 pyserial")
        sys.exit(1)


def main() -> int:
    """
    Start the Continuum Robot V2 GUI application.
    """
    self_check_files()
    self_check_imports()

    from PySide6.QtWidgets import QApplication
    from app.main import ContinuumConsoleApp

    app = QApplication(sys.argv)
    app.setApplicationName("Continuum Robot V2 Operator Console")

    window = ContinuumConsoleApp()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
