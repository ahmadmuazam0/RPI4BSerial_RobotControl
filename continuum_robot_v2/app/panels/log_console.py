"""
log_console.py

Bottom log console with color-coded TX/RX/error/info entries.
"""

from __future__ import annotations

import html
from datetime import datetime

from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton, QTextEdit, QVBoxLayout


class LogConsole(QFrame):
    """
    Lightweight HTML log console.
    """

    MAX_BLOCKS = 1000

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("Panel")

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.document().setMaximumBlockCount(self.MAX_BLOCKS)

        self.clear_button = QPushButton("Clear Log")
        self.clear_button.clicked.connect(self.text.clear)

        button_row = QHBoxLayout()
        button_row.addStretch(1)
        button_row.addWidget(self.clear_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self.text)
        layout.addLayout(button_row)

    def add_info(self, message: str) -> None:
        """
        Add an informational log entry.
        """
        self._append("INFO", message, "#93C5FD")

    def add_tx(self, message: str) -> None:
        """
        Add a transmitted packet log entry.
        """
        self._append("TX", message, "#22C55E")

    def add_rx(self, message: str) -> None:
        """
        Add a received packet log entry.
        """
        self._append("RX", message, "#FACC15")

    def add_error(self, message: str) -> None:
        """
        Add an error log entry.
        """
        self._append("ERROR", message, "#F87171")

    def _append(self, level: str, message: str, color: str) -> None:
        """
        Append one HTML-safe line to the console.
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        safe_level = html.escape(level)
        safe_message = html.escape(message)

        self.text.append(
            f'<span style="color:#9CA3AF;">[{timestamp}]</span> '
            f'<span style="color:{color}; font-weight:700;">{safe_level}</span> '
            f'<span>{safe_message}</span>'
        )
