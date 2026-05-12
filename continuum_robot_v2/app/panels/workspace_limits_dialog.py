"""
workspace_limits_dialog.py

Dialog for editing Tip Target X/Y/Z PWM offset ranges.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from app.workspace_limits_store import WorkspaceLimits


class WorkspaceLimitsDialog(QDialog):
    """
    Edit and validate min/max limits for X, Y, and Z target values.
    """

    def __init__(self, limits: WorkspaceLimits, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Workspace Limits")
        self.setModal(True)
        self.setMinimumWidth(440)

        clean = limits.normalized()

        self.x_min = self._spin(clean.x_min)
        self.x_max = self._spin(clean.x_max)
        self.y_min = self._spin(clean.y_min)
        self.y_max = self._spin(clean.y_max)
        self.z_min = self._spin(clean.z_min)
        self.z_max = self._spin(clean.z_max)

        header = QLabel("Tip Target Value Limits")
        header.setObjectName("Title")

        hint = QLabel(
            "These limits do not change the circular canvas shape. They map "
            "the normalized canvas and Z slider into PWM offset values in microseconds."
        )
        hint.setObjectName("SubTitle")
        hint.setWordWrap(True)

        panel = QFrame()
        panel.setObjectName("Panel")
        grid = QGridLayout(panel)
        grid.setContentsMargins(12, 12, 12, 12)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)

        grid.addWidget(QLabel("Axis"), 0, 0)
        grid.addWidget(QLabel("Min"), 0, 1)
        grid.addWidget(QLabel("Max"), 0, 2)

        grid.addWidget(QLabel("X"), 1, 0)
        grid.addWidget(self.x_min, 1, 1)
        grid.addWidget(self.x_max, 1, 2)

        grid.addWidget(QLabel("Y"), 2, 0)
        grid.addWidget(self.y_min, 2, 1)
        grid.addWidget(self.y_max, 2, 2)

        grid.addWidget(QLabel("Z"), 3, 0)
        grid.addWidget(self.z_min, 3, 1)
        grid.addWidget(self.z_max, 3, 2)

        reset_button = QPushButton("Reset Defaults")
        reset_button.clicked.connect(self._reset_defaults)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(header)
        layout.addWidget(hint)
        layout.addWidget(panel)
        layout.addWidget(reset_button)
        layout.addWidget(buttons)

    def _spin(self, value: float) -> QDoubleSpinBox:
        """
        Create a numeric spin box for target limits.
        """
        spin = QDoubleSpinBox()
        spin.setDecimals(4)
        spin.setRange(-100000.0, 100000.0)
        spin.setSingleStep(0.1)
        spin.setValue(float(value))
        return spin

    def _reset_defaults(self) -> None:
        """
        Restore safe default limits.
        """
        self.x_min.setValue(-350.0)
        self.x_max.setValue(350.0)
        self.y_min.setValue(-350.0)
        self.y_max.setValue(350.0)
        self.z_min.setValue(-120.0)
        self.z_max.setValue(120.0)

    def limits(self) -> WorkspaceLimits:
        """
        Return edited limits.
        """
        return WorkspaceLimits(
            x_min=self.x_min.value(),
            x_max=self.x_max.value(),
            y_min=self.y_min.value(),
            y_max=self.y_max.value(),
            z_min=self.z_min.value(),
            z_max=self.z_max.value(),
        ).normalized()

    def accept(self) -> None:  # type: ignore[override]
        """
        Validate before closing.
        """
        if self.x_min.value() >= self.x_max.value():
            QMessageBox.warning(self, "Invalid X Limits", "X min must be lower than X max.")
            return
        if self.y_min.value() >= self.y_max.value():
            QMessageBox.warning(self, "Invalid Y Limits", "Y min must be lower than Y max.")
            return
        if self.z_min.value() >= self.z_max.value():
            QMessageBox.warning(self, "Invalid Z Limits", "Z min must be lower than Z max.")
            return

        super().accept()
