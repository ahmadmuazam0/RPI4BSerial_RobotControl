"""
pwm_tab.py

Direct PWM console tab for manual actuator pulse control.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QGridLayout, QPushButton, QVBoxLayout, QWidget

from app.config import ACTUATOR_COUNT, SERVO_MAX_US, SERVO_MIN_US
from app.solver import ContinuumSolver
from app.widgets import ActuatorCard
from app.workspace_limits_store import WorkspaceLimits


class PwmTab(QWidget):
    """
    Direct PWM control panel.

    Contains 4 actuator cards and a Live Send toggle.
    """

    pwm_command = Signal(list)

    def __init__(self, solver: ContinuumSolver) -> None:
        super().__init__()
        self.solver = solver

        self.live_send = QPushButton()
        self.live_send.setObjectName("LiveSwitch")
        self.live_send.setCheckable(True)
        self.live_send.setChecked(False)
        self.live_send.setMinimumHeight(46)
        self.live_send.setToolTip("Toggle continuous PWM streaming while in GUI mode.")
        self._update_live_send_button(self.live_send.isChecked())

        self.send_now_button = QPushButton("Send PWM Now")
        self.home_all_button = QPushButton("Set All HOME")

        self.workspace_limits = WorkspaceLimits()
        self._syncing_from_other_panel = False
        self.cards = [ActuatorCard(i) for i in range(ACTUATOR_COUNT)]

        grid = QGridLayout()
        grid.setSpacing(10)

        for i, card in enumerate(self.cards):
            row = i // 2
            col = i % 2
            grid.addWidget(card, row, col)

        control_panel = QFrame()
        control_panel.setObjectName("Panel")
        control_layout = QVBoxLayout(control_panel)
        control_layout.setContentsMargins(12, 12, 12, 12)
        control_layout.setSpacing(10)
        control_layout.addWidget(self.live_send)
        control_layout.addWidget(self.send_now_button)
        control_layout.addWidget(self.home_all_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)
        layout.addLayout(grid)
        layout.addWidget(control_panel)
        layout.addStretch(1)

        for card in self.cards:
            card.pulse_changed.connect(self._on_pulse_changed)

        self.live_send.toggled.connect(self._update_live_send_button)
        self.send_now_button.clicked.connect(self.send_current)
        self.home_all_button.clicked.connect(self.set_home_all)

    def _update_live_send_button(self, checked: bool) -> None:
        """
        Update the PWM Console switch-style Live Send button text.
        """
        self.live_send.setText("Live Send: ON" if checked else "Live Send: OFF")

    def pulses(self) -> list[int]:
        """
        Return all actuator pulse values.
        """
        return [card.pulse() for card in self.cards]

    def set_pulses(self, pulses: list[int], emit_live: bool = False) -> None:
        """
        Update actuator cards from a pulse list.

        emit_live is False when another panel has already sent the command.
        That keeps the panels synchronized without creating a second serial TX.
        """
        self._syncing_from_other_panel = not emit_live
        try:
            for card, pulse in zip(self.cards, pulses):
                card.set_pulse(int(pulse))
        finally:
            self._syncing_from_other_panel = False

        if emit_live and self.live_send.isChecked():
            self.send_current()

    def set_workspace_limits(self, limits: WorkspaceLimits) -> None:
        """
        Apply saved PWM safety limits to the PWM Console sliders.

        When enforcement is ON, the console itself becomes hard-limited so the
        operator cannot drag A1/A2 outside X limits or A3/A4 outside Y limits.
        When enforcement is OFF, sliders return to global actuator bounds for
        free mechanical range testing.
        """
        self.workspace_limits = limits.normalized()
        self._syncing_from_other_panel = True
        try:
            if self.workspace_limits.enforce_limits:
                ranges = [
                    (self.workspace_limits.x_min, self.workspace_limits.x_max),
                    (self.workspace_limits.x_min, self.workspace_limits.x_max),
                    (self.workspace_limits.y_min, self.workspace_limits.y_max),
                    (self.workspace_limits.y_min, self.workspace_limits.y_max),
                ]
                for card, (low, high) in zip(self.cards, ranges):
                    card.set_pulse_range(int(low), int(high))
            else:
                for card in self.cards:
                    card.set_pulse_range(SERVO_MIN_US, SERVO_MAX_US)
        finally:
            self._syncing_from_other_panel = False

    def limited_pulses(self, pulses: list[int]) -> list[int]:
        """
        Return pulses clamped according to current PWM safety setting.
        """
        clean = self.workspace_limits.normalized()
        if not clean.enforce_limits:
            return [max(SERVO_MIN_US, min(SERVO_MAX_US, int(v))) for v in pulses]

        ranges = [
            (clean.x_min, clean.x_max),
            (clean.x_min, clean.x_max),
            (clean.y_min, clean.y_max),
            (clean.y_min, clean.y_max),
        ]
        out: list[int] = []
        for value, (low, high) in zip(pulses, ranges):
            out.append(max(int(low), min(int(high), int(value))))
        return out

    def set_home_all(self) -> None:
        """
        Set all actuators to HOME and optionally send.
        """
        self.set_pulses(self.solver.home_pulses())
        if self.live_send.isChecked():
            self.send_current()

    def send_current(self) -> None:
        """
        Emit the current PWM command.
        """
        self.pwm_command.emit(self.limited_pulses(self.pulses()))

    def _on_pulse_changed(self, index: int, pulse: int) -> None:
        """
        Handle individual actuator pulse changes.
        """
        del index, pulse

        if self._syncing_from_other_panel:
            return

        if self.live_send.isChecked():
            self.send_current()
