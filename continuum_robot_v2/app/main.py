"""
main.py

Main window and application wiring for Continuum Robot V2 Operator Console.
"""

from __future__ import annotations

import json

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractButton,
    QHBoxLayout,
    QMainWindow,
    QPushButton,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.config import APP_NAME, APP_SUBTITLE, LAST_TX_CLEAR_MS, THEMES, SERVO_MAX_US, SERVO_MIN_US
from app.pin_info_store import load_pin_info_settings, save_pin_info_settings
from app.ui_settings_store import load_ui_settings, save_ui_settings
from app.workspace_limits_store import load_workspace_limits, save_workspace_limits
from app.panels.connection_dialog import ConnectionDialog
from app.panels.log_console import LogConsole
from app.panels.menu_drawer import MenuDrawer
from app.panels.pwm_tab import PwmTab
from app.panels.system_rail import SystemRail
from app.panels.tip_target_tab import TipTargetTab
from app.protocol import Protocol
from app.solver import ContinuumSolver
from app.transport import SerialSettings, SerialTransport
from app.widgets import SmallHeader


class ContinuumConsoleApp(QMainWindow):
    """
    Main GUI application window.

    Responsibilities:
    - create panels
    - wire panel signals to protocol/transport
    - parse received packets
    - update operator status
    """

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle(f"{APP_NAME} - {APP_SUBTITLE}")
        self.resize(1280, 820)

        self.protocol = Protocol()
        self.transport = SerialTransport()
        self.solver = ContinuumSolver()

        # SAFE is the initial mode. Mode selection is the only GUI-side safety gate.
        self.current_mode = "SAFE"

        # Persistent operator settings live in the user's home folder.
        self.pin_info_settings = load_pin_info_settings()
        self.workspace_limits = load_workspace_limits()
        self.ui_settings = load_ui_settings()

        self.rail = SystemRail()
        self.tip_tab = TipTargetTab(self.solver)
        self.tip_tab.set_workspace_limits(self.workspace_limits)
        self.pwm_tab = PwmTab(self.solver)
        self.pwm_tab.set_workspace_limits(self.workspace_limits)
        self.current_pulses = self.tip_tab.current_pulses()
        self.pwm_tab.set_pulses(self.current_pulses)
        self.log_console = LogConsole()
        self.log_console.setMinimumHeight(80)
        self.log_console.setVisible(self.ui_settings.show_log_console)

        self.menu_drawer = MenuDrawer(
            self.pin_info_settings,
            self.workspace_limits,
            self.ui_settings,
            self,
        )
        self.menu_drawer.setVisible(False)

        self.tabs = QTabWidget()
        self.tabs.addTab(self.tip_tab, "Tip Target")
        self.tabs.addTab(self.pwm_tab, "PWM Console")

        header = SmallHeader(APP_NAME, APP_SUBTITLE)
        self.menu_button = QPushButton("☰")
        self.menu_button.setObjectName("MenuButton")
        self.menu_button.setFixedSize(46, 38)
        self.menu_button.setToolTip("Open application menu")

        header_row = QHBoxLayout()
        header_row.addWidget(header)
        header_row.addStretch(1)
        header_row.addWidget(self.menu_button)

        center = QWidget()
        center.setMinimumHeight(560)
        center_layout = QVBoxLayout(center)
        center_layout.setContentsMargins(10, 10, 10, 10)
        center_layout.setSpacing(10)
        center_layout.addLayout(header_row)
        center_layout.addWidget(self.tabs, 1)

        # Keep the System Rail outside the vertical splitter. This makes the
        # bottom log console resize only the center/canvas area, not the rail.
        self.vertical_splitter = QSplitter(Qt.Vertical)
        self.vertical_splitter.addWidget(center)
        self.vertical_splitter.addWidget(self.log_console)
        self.vertical_splitter.setStretchFactor(0, 3)
        self.vertical_splitter.setStretchFactor(1, 1)
        self.vertical_splitter.setChildrenCollapsible(False)
        self.vertical_splitter.setSizes([620, 200])

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(self.rail, 0)
        root_layout.addWidget(self.vertical_splitter, 1)
        root_layout.addWidget(self.menu_drawer, 0)

        self.setCentralWidget(root)
        self._disable_button_focus_rectangles()

        self.last_tx_timer = QTimer(self)
        self.last_tx_timer.setSingleShot(True)
        self.last_tx_timer.timeout.connect(lambda: self.rail.set_last_tx("--"))

        self._apply_theme(self.ui_settings.theme)
        self.rail.set_pin_info(self.pin_info_settings.pins)
        self.rail.set_pin_info_visible(self.pin_info_settings.show_panel)
        self._connect_signals()
        self.log_console.add_info("GUI started in SAFE mode; target/PWM TX is locked")

    def _disable_button_focus_rectangles(self) -> None:
        """
        Disable keyboard-focus rectangles on click-style controls.

        Qt can draw an extra highlighted rectangle around button text after a
        button is clicked. In this operator-console UI it looks like a visual
        artifact, so buttons keep mouse interaction but do not take focus.
        Sliders, spin boxes, and text fields keep their normal focus behavior.
        """
        for button in self.findChildren(QAbstractButton):
            button.setFocusPolicy(Qt.NoFocus)

    def _connect_signals(self) -> None:
        """
        Connect UI, protocol, and transport signals.
        """
        self.rail.connect_clicked.connect(self._open_connection_dialog)
        self.rail.disconnect_clicked.connect(self.transport.disconnect_serial)
        self.rail.mode_changed.connect(self._send_mode)
        self.rail.action_requested.connect(self._send_action)

        self.menu_button.clicked.connect(self._toggle_menu_drawer)
        self.menu_drawer.close_requested.connect(self._hide_menu_drawer)
        self.menu_drawer.theme_changed.connect(self._apply_theme)
        self.menu_drawer.workspace_limits_saved.connect(self._save_workspace_limits)
        self.menu_drawer.pin_info_saved.connect(self._save_pin_info)
        self.menu_drawer.robot_info_visibility_changed.connect(self._set_pin_info_visible)
        self.menu_drawer.log_console_visibility_changed.connect(self._set_log_console_visible)

        self.tip_tab.target_command.connect(self._send_target)
        self.tip_tab.pwm_command.connect(lambda pulses: self._send_pwm(pulses, source="tip"))
        self.pwm_tab.pwm_command.connect(lambda pulses: self._send_pwm(pulses, source="pwm"))

        self.transport.connected.connect(self._on_connected)
        self.transport.disconnected.connect(self._on_disconnected)
        self.transport.rx_line.connect(self._on_rx_line)
        self.transport.tx_line.connect(self._on_tx_line)
        self.transport.error.connect(self._on_transport_error)

    def _toggle_menu_drawer(self) -> None:
        """
        Show or hide the right-side hamburger menu drawer.
        """
        self.menu_drawer.setVisible(not self.menu_drawer.isVisible())

    def _hide_menu_drawer(self) -> None:
        """
        Hide the right-side menu drawer.
        """
        self.menu_drawer.setVisible(False)

    def _apply_theme(self, theme_name: str) -> None:
        """
        Apply and persist selected GUI theme.
        """
        theme = THEMES.get(theme_name)
        if theme is None:
            return

        self.setStyleSheet(theme.stylesheet)
        self.ui_settings.theme = theme_name
        save_ui_settings(self.ui_settings)

    def _save_pin_info(self, pins: list[dict[str, str]]) -> None:
        """
        Save Robot Info / pin assignments from the menu drawer.
        """
        self.pin_info_settings.pins = pins
        save_pin_info_settings(self.pin_info_settings)
        self.rail.set_pin_info(self.pin_info_settings.pins)
        self.log_console.add_info("Robot Info pin assignments saved")

    def _save_workspace_limits(self, limits) -> None:
        """
        Save PWM workspace limits from the menu drawer.
        """
        self.workspace_limits = limits.normalized()
        save_workspace_limits(self.workspace_limits)
        self.tip_tab.set_workspace_limits(self.workspace_limits)
        self.pwm_tab.set_workspace_limits(self.workspace_limits)
        self.current_pulses = self._limit_pwm_for_tx(getattr(self, "current_pulses", self.tip_tab.current_pulses()))
        self.pwm_tab.set_pulses(self.current_pulses)
        self.tip_tab.set_from_pulses(self.current_pulses)
        self.log_console.add_info("PWM workspace limits saved")

    def _set_pin_info_visible(self, visible: bool) -> None:
        """
        Persist Robot Info panel visibility changed from the menu drawer.
        """
        self.pin_info_settings.show_panel = bool(visible)
        save_pin_info_settings(self.pin_info_settings)
        self.rail.set_pin_info_visible(visible)
        self.log_console.add_info(
            "Robot Info panel shown" if visible else "Robot Info panel hidden"
        )

    def _set_log_console_visible(self, visible: bool) -> None:
        """
        Show/hide and persist bottom log console visibility.
        """
        self.ui_settings.show_log_console = bool(visible)
        save_ui_settings(self.ui_settings)
        self.log_console.setVisible(bool(visible))
    def _open_connection_dialog(self) -> None:
        """
        Show the serial connection dialog, unless already connected.
        """
        if self.transport.is_connected():
            self.log_console.add_info("Serial link is already connected")
            return

        dialog = ConnectionDialog(self)
        dialog.connect_requested.connect(self._connect_serial)
        dialog.exec()

    def _connect_serial(self, settings: SerialSettings) -> None:
        """
        Connect to selected serial port.
        """
        self.log_console.add_info(f"Connecting to {settings.port} @ {settings.baud}")
        self.transport.connect_serial(settings)

    def _send_bytes(self, data: bytes, summary: str) -> None:
        """
        Send an encoded packet through serial transport.
        """
        self.transport.send(data)
        self.rail.set_last_tx(summary)
        self.last_tx_timer.start(LAST_TX_CLEAR_MS)

    def _block_tx(self, reason: str) -> None:
        """
        Report a blocked transmit request without touching the serial port.
        """
        self.rail.set_last_tx("blocked")
        self.last_tx_timer.start(LAST_TX_CLEAR_MS)
        self.log_console.add_info(reason)

    def _gui_motion_allowed(self, label: str) -> bool:
        """
        Allow target/PWM packets only in GUI mode.

        Manual mode is for joystick/firmware-side/manual control, so the PC GUI
        must not stream target/PWM values there. Homing mode is only for homing
        actions. SAFE mode blocks motion packets.
        """
        if self.current_mode.upper() != "GUI":
            self._block_tx(f"{self.current_mode} mode active: blocked {label} TX; select GUI mode first")
            return False

        return True

    def _homing_action_allowed(self, action_name: str) -> bool:
        """
        Allow home-stage commands only in HOMING mode.
        """
        if self.current_mode.upper() != "HOMING":
            self._block_tx(f"{self.current_mode} mode active: blocked {action_name}; select HOMING mode first")
            return False

        return True

    def _send_mode(self, mode: str) -> None:
        """
        Send operating mode changes to STM32.

        Mode selection is always transmitted. Target/PWM packets are allowed
        only in GUI mode. Home-stage actions are allowed only in HOMING mode.
        """
        mode = mode.upper()
        self.current_mode = mode
        self.rail.set_mode_status(mode)

        self._send_bytes(self.protocol.make_mode(mode), f"mode:{mode}")

        if mode == "GUI":
            self.log_console.add_info("GUI mode selected: target/PWM TX is allowed")
        elif mode == "HOMING":
            self.log_console.add_info("HOMING mode selected: only homing actions and All Stop are allowed")
        elif mode == "MANUAL":
            self.log_console.add_info("MANUAL mode selected: PC target/PWM TX is blocked")
        else:
            self.log_console.add_info("SAFE mode selected: target/PWM/homing TX is locked")

    def _send_action(self, action_name: str) -> None:
        """
        Send quick action command.

        All Stop is always allowed because it is a safety command. Home-stage
        actions are allowed only in HOMING mode.
        """
        if action_name == "all_stop":
            self._send_bytes(self.protocol.make_stop(), "ALL STOP")
            return

        if not self._homing_action_allowed(action_name):
            return

        self._send_bytes(self.protocol.make_action(action_name), action_name)

    def _limit_pwm_for_tx(self, pulses: list[int]) -> list[int]:
        """
        Clamp any outgoing PWM command according to current safety settings.

        This is the final GUI-side deadlock before serial TX. It protects both
        Tip Target and PWM Console paths, including one-shot sends and Live Send.
        """
        limits = self.workspace_limits.normalized()
        if not limits.enforce_limits:
            return [max(SERVO_MIN_US, min(SERVO_MAX_US, int(v))) for v in pulses]

        axis_ranges = [
            (limits.x_min, limits.x_max),
            (limits.x_min, limits.x_max),
            (limits.y_min, limits.y_max),
            (limits.y_min, limits.y_max),
        ]
        limited: list[int] = []
        for value, (low, high) in zip(pulses, axis_ranges):
            limited.append(max(int(low), min(int(high), int(value))))
        return limited

    def _sync_motor_state(self, pulses: list[int], source: str) -> None:
        """
        Keep Tip Target and PWM Console showing the same last commanded pulses.

        Synchronization happens only after a command is allowed and sent. This
        prevents blocked commands in SAFE/MANUAL/HOMING modes from being shown
        as the robot's current motor state.
        """
        self.current_pulses = [int(v) for v in pulses]

        if source != "pwm":
            self.pwm_tab.set_pulses(self.current_pulses)

        if source != "tip":
            self.tip_tab.set_from_pulses(self.current_pulses)

    def _send_pwm(self, pulses: list[int], source: str = "unknown") -> None:
        """
        Send direct PWM command only in GUI mode.
        """
        if not self._gui_motion_allowed("pwm"):
            return

        limited = self._limit_pwm_for_tx(pulses)
        self._sync_motor_state(limited, source=source)
        self._send_bytes(self.protocol.make_pwm(limited), "pwm")

    def _send_target(self, command: dict) -> None:
        """
        Send clean Tip Target command containing only final pulse_us values.
        """
        if not self._gui_motion_allowed("target"):
            return

        clean_command = dict(command)
        clean_command["pulse_us"] = self._limit_pwm_for_tx(list(clean_command.get("pulse_us", [])))
        self._sync_motor_state(list(clean_command["pulse_us"]), source="tip")
        self._send_bytes(self.protocol.make_target(clean_command), "target")

    def _on_connected(self, port: str, baud: int) -> None:
        """
        Handle successful serial connection.
        """
        self.rail.set_link_status(True, f"{port} @ {baud}")
        self.log_console.add_info(f"Connected to {port} @ {baud}")

    def _on_disconnected(self) -> None:
        """
        Handle serial disconnection.
        """
        self.rail.set_link_status(False)
        self.log_console.add_info("Disconnected")

    def _on_tx_line(self, line: bytes) -> None:
        """
        Log transmitted serial line.
        """
        text = line.decode("utf-8", errors="replace")
        self.log_console.add_tx(text)

    def _on_rx_line(self, line: bytes) -> None:
        """
        Parse and log received serial line.
        """
        result = self.protocol.decode_line(line)

        if not result.ok:
            if result.raw:
                self.log_console.add_rx(result.raw)
            return

        packet = result.packet or {}
        self.log_console.add_rx(json.dumps(packet, separators=(",", ":")))

        packet_type = str(packet.get("type", "")).lower()

        if packet_type == "status":
            self._apply_status_packet(packet)
        elif packet_type == "log":
            level = str(packet.get("level", "info")).lower()
            msg = str(packet.get("msg", ""))
            if level in {"err", "error", "fault"}:
                self.log_console.add_error(msg)
            else:
                self.log_console.add_info(msg)
        elif packet_type == "fault":
            self.log_console.add_error(str(packet))

    def _apply_status_packet(self, packet: dict) -> None:
        """
        Apply STM32 status packet to GUI status cards.
        """
        mode = str(packet.get("mode", "")).upper()
        if mode:
            self.rail.set_mode_status(mode)

        try:
            fault = int(packet.get("fault", 0) or 0)
        except ValueError:
            fault = 0

        if fault != 0:
            self.log_console.add_error(f"STM32 fault flags: {packet.get('fault')}")

    def _on_transport_error(self, message: str) -> None:
        """
        Display transport errors without crashing the GUI.
        """
        self.log_console.add_error(message)

    def closeEvent(self, event) -> None:  # type: ignore[override]
        """
        Ensure the serial thread is closed when the GUI exits.
        """
        self.transport.disconnect_serial()
        event.accept()
