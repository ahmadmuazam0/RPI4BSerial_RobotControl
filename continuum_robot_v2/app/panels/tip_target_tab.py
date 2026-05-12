"""
tip_target_tab.py

Tip Target tab for GUI-based target control.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHeaderView,
    QLabel,
    QPushButton,
    QSlider,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
)

from app.config import ACTUATOR_COUNT, RIGHT_PANEL_MIN_WIDTH
from app.solver import ContinuumSolver, Target
from app.widgets import CenterMarkedSlider, WorkspaceCanvas
from app.workspace_limits_store import WorkspaceLimits


class TipTargetTab(QWidget):
    """
    Tip target control panel.

    The circular workspace stays fixed visually. Operator X/Y/Z min/max limits
    are edited from the top-right menu and are applied as absolute PWM pulse limits:
    - normalized X/Y canvas values are mapped into configured X/Y pulse ranges
    - normalized Z slider value is mapped into the configured Z pulse range
    - current STM32 packets still send only final pulse_us values
    """

    target_command = Signal(object)
    pwm_command = Signal(list)

    def __init__(self, solver: ContinuumSolver) -> None:
        super().__init__()
        self.solver = solver
        self.workspace_limits = WorkspaceLimits()
        self._syncing_from_other_panel = False

        self.canvas = WorkspaceCanvas()

        self.z_slider = CenterMarkedSlider(Qt.Vertical)
        self.z_slider.setRange(0, 1000)
        self.z_slider.setValue(500)
        self.z_slider.setMinimumHeight(240)
        self.z_slider.setFixedWidth(34)

        self.live_send = QPushButton()
        self.live_send.setObjectName("LiveSwitch")
        self.live_send.setCheckable(True)
        self.live_send.setChecked(True)
        self.live_send.setMinimumHeight(44)
        self.live_send.setToolTip("Toggle continuous target streaming while in GUI mode.")
        self._update_live_send_button(self.live_send.isChecked())

        self.reset_button = QPushButton("Reset Target")
        self.send_pwm_button = QPushButton("Send Current PWM")
        self.send_pwm_button.setObjectName("Primary")
        self.send_pwm_button.setToolTip(
            "Send the currently previewed actuator PWM values once. This only transmits in GUI mode."
        )

        self.target_table, self.target_items = self._make_value_table(
            [
                ("X PWM", "+0 us"),
                ("Y PWM", "+0 us"),
                ("Z PWM", "+0 us"),
                ("X norm", "+0.000"),
                ("Y norm", "+0.000"),
                ("Z norm", "0.500"),
            ]
        )
        self.pwm_table, self.pwm_items = self._make_value_table(
            [(f"A{i + 1}", "-- us") for i in range(ACTUATOR_COUNT)]
        )

        workspace_panel = QFrame()
        workspace_panel.setObjectName("Panel")

        workspace_layout = QHBoxLayout(workspace_panel)
        workspace_layout.setContentsMargins(12, 12, 12, 12)
        workspace_layout.setSpacing(12)
        workspace_layout.addWidget(self.canvas, 1)

        z_panel = QFrame()
        z_panel.setObjectName("InlinePanel")
        z_panel.setFixedWidth(52)
        z_block = QVBoxLayout(z_panel)
        z_block.setContentsMargins(0, 0, 0, 0)
        z_block.setSpacing(6)
        z_plus = QLabel("Z+")
        z_plus.setObjectName("PanelTitle")
        z_plus.setAlignment(Qt.AlignCenter)
        z_minus = QLabel("Z-")
        z_minus.setObjectName("PanelTitle")
        z_minus.setAlignment(Qt.AlignCenter)
        z_block.addWidget(z_plus, 0, Qt.AlignHCenter)
        z_block.addWidget(self.z_slider, 1, Qt.AlignHCenter)
        z_block.addWidget(z_minus, 0, Qt.AlignHCenter)
        workspace_layout.addWidget(z_panel, 0)

        target_panel = self._build_target_panel()
        pwm_panel = self._build_pwm_panel()
        control_panel = self._build_control_panel()

        right_column_widget = QWidget()
        right_column_widget.setMinimumWidth(RIGHT_PANEL_MIN_WIDTH)

        right_column = QVBoxLayout(right_column_widget)
        right_column.setContentsMargins(0, 0, 0, 0)
        right_column.setSpacing(10)
        right_column.addWidget(target_panel)
        right_column.addWidget(pwm_panel)
        right_column.addWidget(control_panel)
        right_column.addStretch(1)

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(workspace_panel)
        splitter.addWidget(right_column_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)
        splitter.setChildrenCollapsible(False)
        splitter.setSizes([1000, RIGHT_PANEL_MIN_WIDTH + 70])

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(10)
        main_layout.addWidget(splitter, 1)

        self.canvas.target_changed.connect(self._on_target_changed)
        self.z_slider.valueChanged.connect(self._on_z_changed)
        self.reset_button.clicked.connect(self.reset_target)
        self.send_pwm_button.clicked.connect(self.send_current_pwm)
        self.live_send.toggled.connect(self._update_live_send_button)

        self.set_workspace_limits(self.workspace_limits)
        self._update_preview(send=False)

    def set_workspace_limits(self, limits: WorkspaceLimits) -> None:
        """
        Apply saved X/Y/Z absolute PWM pulse limits.
        """
        self.workspace_limits = limits.normalized()
        self.canvas.set_axis_limits(
            self.workspace_limits.x_min,
            self.workspace_limits.x_max,
            self.workspace_limits.y_min,
            self.workspace_limits.y_max,
        )
        # When safety enforcement is disabled, make the canvas free-moving
        # inside the full rectangular workspace so mechanical limits can be
        # explored before committing deadlock limits.
        self.canvas.set_free_move_enabled(not self.workspace_limits.enforce_limits)
        self._update_preview(send=False)

    def _title_label(self, text: str) -> QLabel:
        """
        Create a bold panel title label.
        """
        label = QLabel(text)
        label.setObjectName("PanelTitle")
        return label

    def _make_value_table(self, rows: list[tuple[str, str]]) -> tuple[QTableWidget, dict[str, QTableWidgetItem]]:
        """
        Create a compact two-column read-only table for aligned panel values.
        """
        table = QTableWidget(len(rows), 2)
        table.setObjectName("ValueTable")
        table.setColumnCount(2)
        table.setRowCount(len(rows))
        table.setHorizontalHeaderLabels(["Name", "Value"])
        table.horizontalHeader().hide()
        table.verticalHeader().hide()
        table.setShowGrid(True)
        table.setAlternatingRowColors(False)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.NoSelection)
        table.setFocusPolicy(Qt.NoFocus)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        value_items: dict[str, QTableWidgetItem] = {}
        for row, (name, value) in enumerate(rows):
            name_item = QTableWidgetItem(name)
            name_item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)

            value_item = QTableWidgetItem(value)
            value_item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            value_items[name] = value_item

            table.setItem(row, 0, name_item)
            table.setItem(row, 1, value_item)
            table.setRowHeight(row, 24)

        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        table.setMinimumWidth(RIGHT_PANEL_MIN_WIDTH - 24)
        table.setFixedHeight((24 * len(rows)) + 4)
        return table, value_items

    def _build_target_panel(self) -> QFrame:
        """
        Build the right-side target values panel.
        """
        panel = QFrame()
        panel.setObjectName("Panel")
        panel.setMinimumWidth(RIGHT_PANEL_MIN_WIDTH)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        layout.addWidget(self._title_label("Target Values"))
        layout.addWidget(self.target_table)
        return panel

    def _build_pwm_panel(self) -> QFrame:
        """
        Build the right-side PWM preview panel.
        """
        panel = QFrame()
        panel.setObjectName("Panel")
        panel.setMinimumWidth(RIGHT_PANEL_MIN_WIDTH)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        layout.addWidget(self._title_label("PWM Preview"))
        layout.addWidget(self.pwm_table)
        layout.addWidget(self.send_pwm_button)
        return panel

    def _build_control_panel(self) -> QFrame:
        """
        Build the Live Send and Reset Target panel.
        """
        panel = QFrame()
        panel.setObjectName("Panel")
        panel.setMinimumWidth(RIGHT_PANEL_MIN_WIDTH)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.addWidget(self.live_send)
        layout.addWidget(self.reset_button)
        layout.addStretch(1)
        return panel

    def _update_live_send_button(self, checked: bool) -> None:
        """
        Update the switch-style Live Send button text.
        """
        self.live_send.setText("Live Send: ON" if checked else "Live Send: OFF")

    def reset_target(self) -> None:
        """
        Reset target to centered XY and mid Z.
        """
        self.canvas.set_target(0.0, 0.0, emit_signal=False)
        self.z_slider.setValue(500)
        self._update_preview(send=True)

    def send_current_pwm(self) -> None:
        """
        Send the currently previewed PWM values once.
        """
        self.pwm_command.emit(self.current_pulses())

    def set_from_pulses(self, pulses: list[int]) -> None:
        """
        Update Tip Target position from externally sent actuator pulses.

        The PWM Console can command arbitrary A1..A4 pulse values. This method
        estimates the nearest X/Y/Z target using the same simple mapping used by
        the placeholder solver, then updates the canvas, Z slider, Target Values,
        and PWM Preview without re-transmitting another command.
        """
        if len(pulses) < 4:
            return

        limits = self.workspace_limits.normalized()
        a1, a2, a3, a4 = [float(v) for v in pulses[:4]]

        x_half = max(1.0, (limits.x_max - limits.x_min) * 0.5)
        y_half = max(1.0, (limits.y_max - limits.y_min) * 0.5)
        z_span = max(1.0, limits.z_max - limits.z_min)

        x_norm = ((a1 - a2) * 0.5) / x_half
        y_norm = ((a3 - a4) * 0.5) / y_half
        z_pwm = (a1 + a2 + a3 + a4) * 0.25
        z_norm = (z_pwm - limits.z_min) / z_span

        x_norm = max(-1.0, min(1.0, x_norm))
        y_norm = max(-1.0, min(1.0, y_norm))
        z_norm = max(0.0, min(1.0, z_norm))

        self._syncing_from_other_panel = True
        try:
            self.canvas.set_target(x_norm, y_norm, emit_signal=False)
            self.z_slider.blockSignals(True)
            self.z_slider.setValue(int(round(z_norm * 1000.0)))
            self.z_slider.blockSignals(False)
            self._update_preview(send=False)

            # Preserve the exact PWM values sent by PWM Console in the preview
            # table. The inverse X/Y/Z estimate is approximate for arbitrary
            # manual PWM combinations, but the motor pulse display must match
            # the last command exactly.
            for i, pulse in enumerate(pulses[:ACTUATOR_COUNT]):
                self.pwm_items[f"A{i + 1}"].setText(f"{int(pulse)} us")
        finally:
            self.z_slider.blockSignals(False)
            self._syncing_from_other_panel = False

    def current_target(self) -> Target:
        """
        Return the current normalized target used by the preview solver.
        """
        x_norm, y_norm = self.canvas.target()
        z = self.z_slider.value() / 1000.0
        return Target(x=x_norm, y=y_norm, z=z)

    @staticmethod
    def _map_range(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
        """
        Map value from one range into another range.
        """
        if abs(in_max - in_min) < 1e-9:
            return out_min
        ratio = (value - in_min) / (in_max - in_min)
        return out_min + ratio * (out_max - out_min)

    def current_pwm_offsets(self) -> tuple[float, float, float]:
        """
        Return X/Y/Z absolute PWM values after applying saved limits.
        """
        target = self.current_target()
        limits = self.workspace_limits
        mapped_x = self._map_range(target.x, -1.0, 1.0, limits.x_min, limits.x_max)
        mapped_y = self._map_range(target.y, -1.0, 1.0, limits.y_min, limits.y_max)
        mapped_z = self._map_range(target.z, 0.0, 1.0, limits.z_min, limits.z_max)
        return mapped_x, mapped_y, mapped_z

    def current_pulses(self) -> list[int]:
        """
        Return the current PWM preview pulses.
        """
        return self.solver.solve(self.current_target(), self.workspace_limits)

    def _on_target_changed(self, x: float, y: float) -> None:
        """
        Handle workspace target changes.
        """
        del x, y
        if self._syncing_from_other_panel:
            return
        self._update_preview(send=self.live_send.isChecked())

    def _on_z_changed(self, value: int) -> None:
        """
        Handle Z slider changes.
        """
        del value
        if self._syncing_from_other_panel:
            return
        self._update_preview(send=self.live_send.isChecked())

    def _build_target_command(self, target: Target, pulses: list[int]) -> dict:
        """
        Build the clean target command payload for the protocol layer.

        X/Y/Z absolute PWM values are kept on screen for the operator. Current
        STM32 firmware executes final pulse_us values, so only pulse_us is sent.
        """
        del target
        return {"pulse_us": pulses}

    def _update_preview(self, send: bool) -> None:
        """
        Refresh target labels and PWM preview.
        """
        target = self.current_target()
        pulses = self.solver.solve(target, self.workspace_limits)
        mapped_x, mapped_y, mapped_z = self.current_pwm_offsets()

        self.target_items["X PWM"].setText(f"{mapped_x:.0f} us")
        self.target_items["Y PWM"].setText(f"{mapped_y:.0f} us")
        self.target_items["Z PWM"].setText(f"{mapped_z:.0f} us")
        self.target_items["X norm"].setText(f"{target.x:+.3f}")
        self.target_items["Y norm"].setText(f"{target.y:+.3f}")
        self.target_items["Z norm"].setText(f"{target.z:.3f}")

        for i, pulse in enumerate(pulses):
            self.pwm_items[f"A{i + 1}"].setText(f"{pulse} us")

        if send:
            self.target_command.emit(self._build_target_command(target, pulses))
