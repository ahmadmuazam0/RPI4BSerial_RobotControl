"""
pin_info_dialog.py

Dialog for editing operator-visible robot pin assignments.

The table is intentionally simple: each row has a pin/connector identifier and
an operator-friendly name. Saved rows are shown below the System Rail status
cards and are persisted between GUI launches.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from app.widgets import NoFocusItemDelegate


class PinInfoDialog(QDialog):
    """
    Editor for pin number/name pairs.
    """

    def __init__(self, pins: list[dict[str, str]], parent=None) -> None:
        super().__init__(parent)

        self.setWindowTitle("Robot Pin Assignments")
        self.setModal(True)
        self.resize(560, 420)

        self.table = QTableWidget(0, 2)
        self.table.setObjectName("PinInfoTable")
        self.table.setItemDelegate(NoFocusItemDelegate(self.table))
        self.table.setHorizontalHeaderLabels(["Pin / Connector", "Name / Function"])
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.verticalHeader().setDefaultSectionSize(34)
        self.table.horizontalHeader().setMinimumHeight(34)
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.horizontalHeader().setMinimumSectionSize(130)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 150)

        for row in pins:
            self._append_row(row.get("pin", ""), row.get("name", ""))

        if self.table.rowCount() == 0:
            self._append_row("", "")

        self.add_button = QPushButton("Add Row")
        self.remove_button = QPushButton("Remove Selected")
        self.save_button = QPushButton("Save")
        self.save_button.setObjectName("Primary")
        self.cancel_button = QPushButton("Cancel")

        top_text = QLabel(
            "Edit the pin/connector list shown below the System Rail status panel. "
            "Use names that are useful during wiring, testing, and debugging."
        )
        top_text.setWordWrap(True)
        top_text.setObjectName("SubTitle")

        edit_row = QHBoxLayout()
        edit_row.addWidget(self.add_button)
        edit_row.addWidget(self.remove_button)
        edit_row.addStretch(1)

        button_row = QHBoxLayout()
        button_row.addStretch(1)
        button_row.addWidget(self.cancel_button)
        button_row.addWidget(self.save_button)

        layout = QVBoxLayout(self)
        layout.addWidget(top_text)
        layout.addWidget(self.table, 1)
        layout.addLayout(edit_row)
        layout.addLayout(button_row)

        self.add_button.clicked.connect(lambda: self._append_row("", ""))
        self.remove_button.clicked.connect(self._remove_selected)
        self.cancel_button.clicked.connect(self.reject)
        self.save_button.clicked.connect(self.accept)

    def pins(self) -> list[dict[str, str]]:
        """
        Return the edited pin rows as clean dictionaries.
        """
        rows: list[dict[str, str]] = []
        for row in range(self.table.rowCount()):
            pin_item = self.table.item(row, 0)
            name_item = self.table.item(row, 1)
            pin = pin_item.text().strip() if pin_item else ""
            name = name_item.text().strip() if name_item else ""

            if pin or name:
                rows.append({"pin": pin, "name": name})

        return rows

    def _append_row(self, pin: str, name: str) -> None:
        """
        Append one editable pin assignment row.
        """
        row = self.table.rowCount()
        self.table.insertRow(row)

        pin_item = QTableWidgetItem(pin)
        name_item = QTableWidgetItem(name)

        pin_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.table.setItem(row, 0, pin_item)
        self.table.setItem(row, 1, name_item)
        self.table.setRowHeight(row, 34)
        self.table.setCurrentCell(row, 0)

    def _remove_selected(self) -> None:
        """
        Remove the selected table row.
        """
        row = self.table.currentRow()
        if row >= 0:
            self.table.removeRow(row)

        if self.table.rowCount() == 0:
            self._append_row("", "")
