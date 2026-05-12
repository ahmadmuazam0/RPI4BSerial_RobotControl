"""
system_rail.py

Left sidebar System Rail for operator controls and compact status cards.

The application menu is intentionally not part of this rail. The global menu is
opened from the top-right hamburger button in the main header.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGridLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.widgets import StatusCard


class SystemRail(QFrame):
    """
    Left operator control rail.

    Signals are emitted to the main window; this widget does not directly talk
    to serial transport.
    """

    connect_clicked = Signal()
    disconnect_clicked = Signal()
    mode_changed = Signal(str)
    action_requested = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("Panel")
        self.setFixedWidth(260)

        self.connect_button = QPushButton("Connect...")
        self.connect_button.setObjectName("Primary")
        self.disconnect_button = QPushButton("Disconnect")

        self.mode_group = QButtonGroup(self)
        self.mode_buttons: dict[str, QRadioButton] = {}

        for mode in ["Manual", "GUI", "Homing", "Safe"]:
            button = QRadioButton(mode)
            button.setMinimumHeight(42)
            self.mode_group.addButton(button)
            self.mode_buttons[mode.upper()] = button

        self.mode_buttons["SAFE"].setChecked(True)

        self.home_stage_1 = QPushButton("Home Stage 1")
        self.home_stage_2 = QPushButton("Home Stage 2")
        self.home_all = QPushButton("Home All")
        self.all_stop = QPushButton("All Stop")
        self.all_stop.setObjectName("Danger")

        self.link_card = StatusCard("Link", "Disconnected")
        self.mode_card = StatusCard("Mode", "SAFE")
        self.safety_card = StatusCard("Safety", "Locked")
        self.last_tx_card = StatusCard("Last TX", "--")
        self.robot_info_panel = self._build_robot_info_panel()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QLabel("System Rail")
        title.setObjectName("Title")
        layout.addWidget(title)

        layout.addWidget(self.connect_button)
        layout.addWidget(self.disconnect_button)

        layout.addWidget(self._section_label("Operating Modes"))
        for mode in ["MANUAL", "GUI", "HOMING", "SAFE"]:
            layout.addWidget(self.mode_buttons[mode])

        layout.addWidget(self._section_label("Quick Actions"))

        action_grid = QGridLayout()
        action_grid.addWidget(self.home_stage_1, 0, 0)
        action_grid.addWidget(self.home_stage_2, 0, 1)
        action_grid.addWidget(self.home_all, 1, 0)
        action_grid.addWidget(self.all_stop, 1, 1)
        layout.addLayout(action_grid)

        layout.addWidget(self._section_label("Status"))
        layout.addWidget(self.link_card)
        layout.addWidget(self.mode_card)
        layout.addWidget(self.safety_card)
        layout.addWidget(self.last_tx_card)
        layout.addWidget(self.robot_info_panel)

        layout.addStretch(1)

        self.connect_button.clicked.connect(self.connect_clicked)
        self.disconnect_button.clicked.connect(self.disconnect_clicked)

        for mode_name, button in self.mode_buttons.items():
            button.toggled.connect(lambda checked, m=mode_name: self._on_mode_toggled(m, checked))

        self.home_stage_1.clicked.connect(lambda: self.action_requested.emit("home_stage_1"))
        self.home_stage_2.clicked.connect(lambda: self.action_requested.emit("home_stage_2"))
        self.home_all.clicked.connect(lambda: self.action_requested.emit("home_all"))
        self.all_stop.clicked.connect(lambda: self.action_requested.emit("all_stop"))

    def _section_label(self, text: str) -> QLabel:
        """
        Create a bold section title for the System Rail.
        """
        label = QLabel(text)
        label.setObjectName("PanelTitle")
        return label

    def _build_robot_info_panel(self) -> QFrame:
        """
        Build the Robot Info panel shown below status cards.
        """
        panel = QFrame()
        panel.setObjectName("Panel")

        self.robot_info_title = QLabel("Robot Info")
        self.robot_info_title.setObjectName("PanelTitle")

        self.robot_info_rows = QWidget()
        self.robot_info_rows_layout = QGridLayout(self.robot_info_rows)
        self.robot_info_rows_layout.setContentsMargins(0, 0, 0, 0)
        self.robot_info_rows_layout.setHorizontalSpacing(8)
        self.robot_info_rows_layout.setVerticalSpacing(4)

        self.robot_info_scroll = QScrollArea()
        self.robot_info_scroll.setWidgetResizable(True)
        self.robot_info_scroll.setFrameShape(QFrame.NoFrame)
        self.robot_info_scroll.setMinimumHeight(92)
        self.robot_info_scroll.setMaximumHeight(180)
        self.robot_info_scroll.setWidget(self.robot_info_rows)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)
        layout.addWidget(self.robot_info_title)
        layout.addWidget(self.robot_info_scroll)

        return panel

    def set_pin_info(self, pins: list[dict[str, str]]) -> None:
        """
        Replace the Robot Info panel contents with saved pin assignments.
        """
        while self.robot_info_rows_layout.count():
            item = self.robot_info_rows_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not pins:
            empty = QLabel("No pin assignments saved")
            empty.setObjectName("SubTitle")
            empty.setWordWrap(True)
            self.robot_info_rows_layout.addWidget(empty, 0, 0, 1, 2)
            return

        for row, item in enumerate(pins):
            pin_text = str(item.get("pin", "")).strip() or "--"
            name_text = str(item.get("name", "")).strip() or "Unnamed"

            pin_label = QLabel(pin_text)
            pin_label.setObjectName("CardValue")
            pin_label.setMinimumWidth(64)
            pin_label.setToolTip(pin_text)

            name_label = QLabel(name_text)
            name_label.setObjectName("SubTitle")
            name_label.setWordWrap(True)
            name_label.setToolTip(name_text)

            self.robot_info_rows_layout.addWidget(pin_label, row, 0)
            self.robot_info_rows_layout.addWidget(name_label, row, 1)

    def set_pin_info_visible(self, visible: bool) -> None:
        """
        Show or hide the Robot Info panel.
        """
        self.robot_info_panel.setVisible(bool(visible))

    def _refresh_button_style(self, button: QPushButton) -> None:
        """
        Re-polish a button after its object name changes.
        """
        button.style().unpolish(button)
        button.style().polish(button)
        button.update()

    def set_link_status(self, connected: bool, text: str = "") -> None:
        """
        Update link status card and the visible Connect button state.
        """
        if connected:
            self.link_card.set_value(text or "Connected")
            self.connect_button.setText("CONNECTED")
            self.connect_button.setObjectName("Connected")
            self.connect_button.setEnabled(False)
        else:
            self.link_card.set_value("Disconnected")
            self.connect_button.setText("Connect...")
            self.connect_button.setObjectName("Primary")
            self.connect_button.setEnabled(True)

        self._refresh_button_style(self.connect_button)

    def set_mode_status(self, mode: str) -> None:
        """
        Update mode and safety status cards.
        """
        clean_mode = mode.upper()
        self.mode_card.set_value(clean_mode)
        self.safety_card.set_value("Locked" if clean_mode == "SAFE" else "Active")

    def set_last_tx(self, text: str) -> None:
        """
        Update last transmitted packet summary.
        """
        self.last_tx_card.set_value(text)

    def _on_mode_toggled(self, mode: str, checked: bool) -> None:
        """
        Emit mode change only when a radio button becomes checked.
        """
        if checked:
            self.mode_changed.emit(mode)
            self.set_mode_status(mode)
