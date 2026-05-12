"""
menu_drawer.py

Right-side hamburger menu drawer for application settings.

The drawer keeps non-operational controls out of the System Rail:
- PWM workspace limits
- panel visibility settings
- theme selection
- robot pin assignment editing
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QHeaderView,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.config import THEMES
from app.pin_info_store import PinInfoSettings
from app.ui_settings_store import UISettings
from app.workspace_limits_store import WorkspaceLimits
from app.widgets import NoFocusItemDelegate, SwitchButton, WheelSafeDoubleSpinBox


class MenuDrawer(QFrame):
    """
    Top-right hamburger side panel.
    """

    close_requested = Signal()
    workspace_limits_saved = Signal(object)
    robot_info_visibility_changed = Signal(bool)
    log_console_visibility_changed = Signal(bool)
    theme_changed = Signal(str)
    pin_info_saved = Signal(list)

    def __init__(
        self,
        pin_settings: PinInfoSettings,
        workspace_limits: WorkspaceLimits,
        ui_settings: UISettings,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("SidePanel")
        self.setFixedWidth(370)

        self.pin_settings = pin_settings
        self.workspace_limits = workspace_limits.normalized()
        self.ui_settings = ui_settings

        self.close_button = QPushButton("Close")
        self.close_button.clicked.connect(self.close_requested)

        title = QLabel("Menu")
        title.setObjectName("Title")

        header = QHBoxLayout()
        header.addWidget(title)
        header.addStretch(1)
        header.addWidget(self.close_button)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_configuration_tab(), "Configuration")
        self.tabs.addTab(self._build_settings_tab(), "Settings")
        self.tabs.addTab(self._build_theme_tab(), "Theme")
        self.tabs.addTab(self._build_pin_tab(), "Pin Assignments")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addLayout(header)
        layout.addWidget(self.tabs, 1)

    def _spin(self, value: float) -> QDoubleSpinBox:
        """
        Create a numeric spin box for absolute PWM pulse limits.
        """
        spin = WheelSafeDoubleSpinBox()
        spin.setDecimals(0)
        spin.setRange(500.0, 2500.0)
        spin.setSingleStep(10.0)
        spin.setValue(float(value))
        spin.setSuffix(" us")
        return spin

    def _switch_button(self, label: str, checked: bool, tooltip: str = "") -> SwitchButton:
        """
        Create a true slider-style ON/OFF switch for menu settings.
        """
        button = SwitchButton(label)
        button.setChecked(bool(checked))
        if tooltip:
            button.setToolTip(tooltip)
        return button

    def _build_configuration_tab(self) -> QFrame:
        """
        Build PWM limit configuration tab.
        """
        panel = QFrame()
        panel.setObjectName("Panel")

        hint = QLabel(
            "Set absolute X/Y/Z PWM pulse limits in microseconds, for example "
            "X = 1000..2100 us. These values are not canvas scaling values."
        )
        hint.setObjectName("SubTitle")
        hint.setWordWrap(True)

        self.x_min_spin = self._spin(self.workspace_limits.x_min)
        self.x_max_spin = self._spin(self.workspace_limits.x_max)
        self.y_min_spin = self._spin(self.workspace_limits.y_min)
        self.y_max_spin = self._spin(self.workspace_limits.y_max)
        self.z_min_spin = self._spin(self.workspace_limits.z_min)
        self.z_max_spin = self._spin(self.workspace_limits.z_max)

        self.enforce_limits_switch = self._switch_button(
            "Enforce PWM safety limits",
            bool(self.workspace_limits.enforce_limits),
            "ON: outgoing pulses are clamped to the configured limits. "
            "OFF: free-move testing uses only global servo bounds and the Tip Target canvas moves freely.",
        )

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)
        grid.addWidget(QLabel("Axis"), 0, 0)
        grid.addWidget(QLabel("Min pulse"), 0, 1)
        grid.addWidget(QLabel("Max pulse"), 0, 2)
        grid.addWidget(QLabel("X"), 1, 0)
        grid.addWidget(self.x_min_spin, 1, 1)
        grid.addWidget(self.x_max_spin, 1, 2)
        grid.addWidget(QLabel("Y"), 2, 0)
        grid.addWidget(self.y_min_spin, 2, 1)
        grid.addWidget(self.y_max_spin, 2, 2)
        grid.addWidget(QLabel("Z"), 3, 0)
        grid.addWidget(self.z_min_spin, 3, 1)
        grid.addWidget(self.z_max_spin, 3, 2)

        self.save_limits_button = QPushButton("Save PWM Limits")
        self.save_limits_button.setObjectName("Primary")
        self.save_limits_button.clicked.connect(self._emit_workspace_limits)

        self.reset_limits_button = QPushButton("Reset Defaults")
        self.reset_limits_button.clicked.connect(self._reset_workspace_limits)

        buttons = QHBoxLayout()
        buttons.addWidget(self.reset_limits_button)
        buttons.addStretch(1)
        buttons.addWidget(self.save_limits_button)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addWidget(QLabel("Absolute PWM Axis Limits"))
        layout.addWidget(hint)
        layout.addLayout(grid)
        layout.addWidget(self.enforce_limits_switch)
        layout.addLayout(buttons)
        layout.addStretch(1)
        return panel

    def _build_settings_tab(self) -> QFrame:
        """
        Build panel visibility settings tab.
        """
        panel = QFrame()
        panel.setObjectName("Panel")

        self.show_robot_info_switch = self._switch_button(
            "Show Robot Info panel",
            bool(self.pin_settings.show_panel),
        )
        self.show_log_console_switch = self._switch_button(
            "Show Debug / Log Console",
            bool(self.ui_settings.show_log_console),
        )

        self.show_robot_info_switch.toggled.connect(self.robot_info_visibility_changed)
        self.show_log_console_switch.toggled.connect(self.log_console_visibility_changed)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        layout.addWidget(QLabel("Panel Visibility"))
        layout.addWidget(self.show_robot_info_switch)
        layout.addWidget(self.show_log_console_switch)
        layout.addStretch(1)
        return panel

    def _build_theme_tab(self) -> QFrame:
        """
        Build theme selection tab.
        """
        panel = QFrame()
        panel.setObjectName("Panel")

        self.theme_combo = QComboBox()
        for theme_name in THEMES.keys():
            self.theme_combo.addItem(theme_name)

        index = self.theme_combo.findText(self.ui_settings.theme)
        if index >= 0:
            self.theme_combo.setCurrentIndex(index)

        self.apply_theme_button = QPushButton("Apply Theme")
        self.apply_theme_button.setObjectName("Primary")
        self.apply_theme_button.clicked.connect(
            lambda: self.theme_changed.emit(self.theme_combo.currentText())
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addWidget(QLabel("Operator Console Theme"))
        layout.addWidget(self.theme_combo)
        layout.addWidget(self.apply_theme_button)
        layout.addStretch(1)
        return panel

    def _build_pin_tab(self) -> QFrame:
        """
        Build editable pin assignment table tab.
        """
        panel = QFrame()
        panel.setObjectName("Panel")

        self.pin_table = QTableWidget(0, 2)
        self.pin_table.setObjectName("PinInfoTable")
        self.pin_table.setItemDelegate(NoFocusItemDelegate(self.pin_table))
        self.pin_table.setHorizontalHeaderLabels(["Pin / Connector", "Name"])
        self.pin_table.verticalHeader().hide()
        self.pin_table.verticalHeader().setDefaultSectionSize(34)
        self.pin_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.pin_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.pin_table.setAlternatingRowColors(False)
        self.pin_table.horizontalHeader().setMinimumHeight(34)
        self.pin_table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.pin_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
        self.pin_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.pin_table.horizontalHeader().setMinimumSectionSize(120)
        self.pin_table.setColumnWidth(0, 128)

        self._load_pin_rows(self.pin_settings.pins)

        add_button = QPushButton("Add Row")
        remove_button = QPushButton("Remove Selected")
        save_button = QPushButton("Save Pin Assignments")
        save_button.setObjectName("Primary")

        add_button.clicked.connect(lambda: self._add_pin_row())
        remove_button.clicked.connect(self._remove_selected_pin_row)
        save_button.clicked.connect(lambda: self.pin_info_saved.emit(self.pins()))

        button_row = QHBoxLayout()
        button_row.addWidget(add_button)
        button_row.addWidget(remove_button)
        button_row.addStretch(1)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addWidget(QLabel("Edit Robot Pin Assignments"))
        layout.addWidget(self.pin_table, 1)
        layout.addLayout(button_row)
        layout.addWidget(save_button)
        return panel

    def _load_pin_rows(self, pins: list[dict[str, str]]) -> None:
        """
        Populate editable pin table.
        """
        self.pin_table.setRowCount(0)
        for item in pins:
            self._add_pin_row(str(item.get("pin", "")), str(item.get("name", "")))

    def _add_pin_row(self, pin: str = "", name: str = "") -> None:
        """
        Add one editable row to the pin table.
        """
        row = self.pin_table.rowCount()
        self.pin_table.insertRow(row)
        pin_item = QTableWidgetItem(pin)
        name_item = QTableWidgetItem(name)
        pin_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.pin_table.setItem(row, 0, pin_item)
        self.pin_table.setItem(row, 1, name_item)
        self.pin_table.setRowHeight(row, 34)

    def _remove_selected_pin_row(self) -> None:
        """
        Remove the currently selected pin table row.
        """
        rows = sorted({idx.row() for idx in self.pin_table.selectedIndexes()}, reverse=True)
        for row in rows:
            self.pin_table.removeRow(row)

    def pins(self) -> list[dict[str, str]]:
        """
        Return edited pin assignments.
        """
        pins: list[dict[str, str]] = []
        for row in range(self.pin_table.rowCount()):
            pin_item = self.pin_table.item(row, 0)
            name_item = self.pin_table.item(row, 1)
            pin = pin_item.text().strip() if pin_item is not None else ""
            name = name_item.text().strip() if name_item is not None else ""
            if pin or name:
                pins.append({"pin": pin, "name": name})
        return pins

    def _reset_workspace_limits(self) -> None:
        """
        Restore default absolute PWM limits in the spin boxes.
        """
        defaults = WorkspaceLimits()
        self.x_min_spin.setValue(defaults.x_min)
        self.x_max_spin.setValue(defaults.x_max)
        self.y_min_spin.setValue(defaults.y_min)
        self.y_max_spin.setValue(defaults.y_max)
        self.z_min_spin.setValue(defaults.z_min)
        self.z_max_spin.setValue(defaults.z_max)
        self.enforce_limits_switch.setChecked(defaults.enforce_limits)

    def _emit_workspace_limits(self) -> None:
        """
        Emit validated absolute PWM workspace limits.
        """
        limits = WorkspaceLimits(
            x_min=self.x_min_spin.value(),
            x_max=self.x_max_spin.value(),
            y_min=self.y_min_spin.value(),
            y_max=self.y_max_spin.value(),
            z_min=self.z_min_spin.value(),
            z_max=self.z_max_spin.value(),
            enforce_limits=self.enforce_limits_switch.isChecked(),
        ).normalized()

        self.x_min_spin.setValue(limits.x_min)
        self.x_max_spin.setValue(limits.x_max)
        self.y_min_spin.setValue(limits.y_min)
        self.y_max_spin.setValue(limits.y_max)
        self.z_min_spin.setValue(limits.z_min)
        self.z_max_spin.setValue(limits.z_max)

        self.workspace_limits_saved.emit(limits)
