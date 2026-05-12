"""
connection_dialog.py

Serial connection dialog for selecting port and baud rate.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from serial.tools import list_ports

from app.config import DEFAULT_BAUD
from app.transport import SerialSettings


class ConnectionDialog(QDialog):
    """
    Visible serial connection dialog.

    Provides:
    - serial port dropdown
    - baud field
    - refresh
    - connect
    - cancel
    """

    connect_requested = Signal(object)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.setWindowTitle("Connect to STM32")
        self.setModal(True)
        self.setMinimumWidth(420)

        self.port_combo = QComboBox()
        self.baud_edit = QLineEdit(str(DEFAULT_BAUD))

        self.refresh_button = QPushButton("Refresh")
        self.connect_button = QPushButton("Connect")
        self.connect_button.setObjectName("Primary")
        self.cancel_button = QPushButton("Cancel")

        form = QFormLayout()
        form.addRow("Serial Port", self.port_combo)
        form.addRow("Baud Rate", self.baud_edit)

        button_row = QHBoxLayout()
        button_row.addWidget(self.refresh_button)
        button_row.addStretch(1)
        button_row.addWidget(self.cancel_button)
        button_row.addWidget(self.connect_button)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Select STM32 serial connection"))
        layout.addLayout(form)
        layout.addLayout(button_row)

        self.refresh_button.clicked.connect(self.refresh_ports)
        self.cancel_button.clicked.connect(self.reject)
        self.connect_button.clicked.connect(self._on_connect)

        self.refresh_ports()

    def refresh_ports(self) -> None:
        """
        Refresh the available serial port list.
        """
        self.port_combo.clear()

        ports = list(list_ports.comports())
        for port in ports:
            label = f"{port.device}  -  {port.description}"
            self.port_combo.addItem(label, port.device)

        if not ports:
            self.port_combo.addItem("No serial ports found", "")

    def _on_connect(self) -> None:
        """
        Validate settings and emit a connection request.
        """
        port = str(self.port_combo.currentData() or "")
        if not port:
            return

        try:
            baud = int(self.baud_edit.text().strip())
        except ValueError:
            self.baud_edit.setText(str(DEFAULT_BAUD))
            baud = DEFAULT_BAUD

        self.connect_requested.emit(SerialSettings(port=port, baud=baud))
        self.accept()
