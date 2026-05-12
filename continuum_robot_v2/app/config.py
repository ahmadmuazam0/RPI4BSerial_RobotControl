"""
config.py

Application-wide configuration for the Continuum Robot V2 GUI.

Keep constants centralized so that firmware/UI tuning is easy and safe.
"""

from __future__ import annotations

from dataclasses import dataclass


APP_NAME = "Continuum Robot V2"
APP_SUBTITLE = "Operator Console"

# The GUI requirement asks for 4 actuator cards.
ACTUATOR_COUNT = 4

# Servo pulse limits in microseconds.
SERVO_MIN_US = 500
SERVO_HOME_US = 1500
SERVO_MAX_US = 2500

# Serial defaults.
DEFAULT_BAUD = 115200
DEFAULT_PORT = ""

# UI update behavior.
LAST_TX_CLEAR_MS = 5000

# Workspace normalized coordinate limits.
TARGET_MIN = -1.0
TARGET_MAX = 1.0
Z_MIN = 0.0
Z_MAX = 1.0

# Display/command mapping limits for the circular XY workspace.
# The canvas shape remains a fixed circle; these values only scale the
# reported X/Y command values.
DEFAULT_X_LIMIT = 1.0
DEFAULT_Y_LIMIT = 1.0
LIMIT_MIN_VALUE = 0.001
LIMIT_MAX_VALUE = 10000.0
LIMIT_DECIMALS = 3

# Wider right-side panels improve readability for target/PWM values.
# The panel is also user-resizable through the Tip Target splitter.
RIGHT_PANEL_MIN_WIDTH = 240


@dataclass(frozen=True)
class Theme:
    """
    One selectable operator-console theme.
    """

    name: str
    stylesheet: str


DARK_PRO_THEME = Theme(
    name="Dark Pro",
    stylesheet="""
    QWidget {
        background: #111827;
        color: #E5E7EB;
        font-family: Ubuntu, DejaVu Sans, Arial;
        font-size: 13px;
    }

    QLabel {
        background: transparent;
    }

    QMainWindow {
        background: #0B1120;
    }

    QFrame#Panel,
    QGroupBox,
    QTabWidget::pane {
        background: #172033;
        border: 1px solid #2B364E;
        border-radius: 10px;
    }

    QFrame#InlinePanel {
        background: transparent;
        border: none;
    }

    QFrame#SidePanel {
        background: #172033;
        border-left: 1px solid #334155;
    }

    QLabel#Title {
        font-size: 20px;
        font-weight: 700;
        color: #F9FAFB;
    }

    QLabel#SubTitle {
        color: #9CA3AF;
    }

    QLabel#CardTitle {
        color: #9CA3AF;
        font-size: 11px;
        font-weight: 700;
    }

    QLabel#PanelTitle {
        color: #F9FAFB;
        font-size: 13px;
        font-weight: 800;
    }

    QLabel#CardValue {
        color: #F9FAFB;
        font-size: 15px;
        font-weight: 700;
        background: transparent;
        padding: 0px;
    }

    QPushButton,
    QRadioButton,
    QCheckBox,
    QTabBar::tab {
        outline: none;
    }

    QPushButton:focus,
    QRadioButton:focus,
    QCheckBox:focus,
    QTabBar::tab:focus {
        outline: none;
    }

    QPushButton {
        background: #26344D;
        border: 1px solid #3D4D68;
        border-radius: 8px;
        padding: 7px 10px;
        color: #F9FAFB;
    }

    QPushButton:hover {
        background: #33435F;
    }

    QPushButton:pressed {
        background: #1F2A40;
    }

    QPushButton#Danger {
        background: #7F1D1D;
        border: 1px solid #B91C1C;
    }

    QPushButton#Danger:hover {
        background: #991B1B;
    }

    QPushButton#Primary {
        background: #1D4ED8;
        border: 1px solid #2563EB;
    }

    QPushButton#Primary:hover {
        background: #2563EB;
    }

    QPushButton#MenuButton {
        background: #26344D;
        border: 1px solid #3D4D68;
        border-radius: 10px;
        color: #F9FAFB;
        font-size: 22px;
        font-weight: 900;
        padding: 4px;
    }

    QPushButton#MenuButton:hover {
        background: #33435F;
    }

    QPushButton#LiveSwitch {
        background: #26344D;
        border: 1px solid #3D4D68;
        color: #F9FAFB;
        border-radius: 10px;
        padding: 10px 12px;
        font-size: 14px;
        font-weight: 800;
    }

    QPushButton#LiveSwitch:checked {
        background: #166534;
        border: 1px solid #22C55E;
        color: #ECFDF5;
    }

    QPushButton#ToggleSwitch {
        background: #334155;
        border: 1px solid #475569;
        color: #E5E7EB;
        border-radius: 10px;
        padding: 10px 12px;
        font-size: 14px;
        font-weight: 800;
        text-align: left;
    }

    QPushButton#ToggleSwitch:checked {
        background: #1D4ED8;
        border: 1px solid #60A5FA;
        color: #EFF6FF;
    }

    QPushButton#Connected,
    QPushButton#Connected:disabled {
        background: #15803D;
        border: 1px solid #22C55E;
        color: #FFFFFF;
        font-weight: 800;
    }

    QComboBox,
    QLineEdit,
    QSpinBox,
    QDoubleSpinBox {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 7px;
        padding: 6px;
        selection-background-color: #2563EB;
    }

    QTabBar::tab {
        background: #111827;
        border: 1px solid #2B364E;
        padding: 9px 16px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        margin-right: 2px;
    }

    QTabBar::tab:selected {
        background: #1F2937;
        color: #FFFFFF;
    }

    QSlider {
        background: transparent;
    }

    QSlider::groove:horizontal {
        height: 11px;
        background: #334155;
        border-radius: 6px;
    }

    QSlider::handle:horizontal {
        width: 28px;
        margin: -9px 0;
        border-radius: 14px;
        background: #93C5FD;
        border: 1px solid #BFDBFE;
    }

    QSlider::groove:vertical {
        width: 7px;
        background: #334155;
        border-radius: 4px;
    }

    QSlider::handle:vertical {
        height: 18px;
        margin: 0 -6px;
        border-radius: 9px;
        background: #93C5FD;
    }

    QRadioButton {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 9px;
        padding: 10px 12px;
        font-size: 15px;
        font-weight: 600;
        min-height: 24px;
    }

    QRadioButton:hover {
        background: #253449;
        border: 1px solid #48607F;
    }

    QRadioButton::indicator {
        width: 18px;
        height: 18px;
        margin-right: 10px;
    }

    QRadioButton::indicator:unchecked {
        border: 2px solid #5B6B84;
        border-radius: 9px;
        background: #111827;
    }

    QRadioButton::indicator:checked {
        border: 2px solid #93C5FD;
        border-radius: 9px;
        background: #2563EB;
    }

    QTableWidget#ValueTable {
        background: #172033;
        alternate-background-color: #172033;
        border: 1px solid #334155;
        border-radius: 6px;
        gridline-color: #334155;
        color: #F9FAFB;
        font-size: 13px;
    }

    QTableWidget#ValueTable::item {
        background: #172033;
        padding: 3px 6px;
        border: none;
    }

    QTableWidget#ValueTable::item:selected,
    QTableWidget#ValueTable::item:selected:active,
    QTableWidget#ValueTable::item:selected:!active {
        background: #172033;
        color: #F9FAFB;
        border: none;
    }

    QTableWidget#ValueTable::item:focus {
        border: none;
        outline: none;
    }

    QMenu {
        background: #172033;
        color: #F9FAFB;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 4px;
    }

    QMenu::item {
        padding: 7px 18px;
        border-radius: 4px;
    }

    QMenu::item:selected {
        background: #26344D;
    }

    QScrollArea {
        background: transparent;
        border: none;
    }

    QTableWidget#PinInfoTable {
        background: #172033;
        border: 1px solid #334155;
        border-radius: 8px;
        gridline-color: #334155;
        color: #F9FAFB;
        selection-background-color: #172033;
        selection-color: #F9FAFB;
        font-size: 13px;
    }

    QTableWidget#PinInfoTable::item {
        background: #172033;
        padding: 5px 8px;
        min-height: 28px;
        border: none;
    }

    QTableWidget#PinInfoTable QLineEdit {
        background: #172033;
        color: #F9FAFB;
        padding: 4px 6px;
        border: none;
    }

    QTableWidget#PinInfoTable::item:selected,
    QTableWidget#PinInfoTable::item:selected:active,
    QTableWidget#PinInfoTable::item:selected:!active {
        background: #172033;
        color: #F9FAFB;
        border: none;
    }

    QTableWidget#PinInfoTable::item:focus {
        border: none;
        outline: none;
    }

    QHeaderView::section {
        background: #1E293B;
        color: #F9FAFB;
        border: 1px solid #334155;
        padding: 8px 8px;
        font-weight: 700;
        min-height: 30px;
    }

    QCheckBox {
        background: transparent;
        spacing: 8px;
        padding: 4px 2px;
        border: none;
    }

    QCheckBox::indicator {
        width: 18px;
        height: 18px;
    }

    QCheckBox::indicator:unchecked {
        border: 2px solid #64748B;
        border-radius: 4px;
        background: #172033;
    }

    QCheckBox::indicator:checked {
        border: 2px solid #60A5FA;
        border-radius: 4px;
        background: #1D4ED8;
    }
    """,
)

LIGHT_LAB_THEME = Theme(
    name="Light Lab",
    stylesheet="""
    QWidget {
        background: #F3F4F6;
        color: #111827;
        font-family: Ubuntu, DejaVu Sans, Arial;
        font-size: 13px;
    }

    QLabel {
        background: transparent;
    }

    QMainWindow {
        background: #E5E7EB;
    }

    QFrame#Panel,
    QGroupBox,
    QTabWidget::pane {
        background: #FFFFFF;
        border: 1px solid #D1D5DB;
        border-radius: 10px;
    }

    QFrame#InlinePanel {
        background: transparent;
        border: none;
    }

    QFrame#SidePanel {
        background: #FFFFFF;
        border-left: 1px solid #CBD5E1;
    }

    QLabel#Title {
        font-size: 20px;
        font-weight: 700;
        color: #111827;
    }

    QLabel#SubTitle {
        color: #6B7280;
    }

    QLabel#CardTitle {
        color: #6B7280;
        font-size: 11px;
        font-weight: 700;
    }

    QLabel#PanelTitle {
        color: #111827;
        font-size: 13px;
        font-weight: 800;
    }

    QLabel#CardValue {
        color: #111827;
        font-size: 15px;
        font-weight: 700;
        background: transparent;
        padding: 0px;
    }

    QPushButton,
    QRadioButton,
    QCheckBox,
    QTabBar::tab {
        outline: none;
    }

    QPushButton:focus,
    QRadioButton:focus,
    QCheckBox:focus,
    QTabBar::tab:focus {
        outline: none;
    }

    QPushButton {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 7px 10px;
    }

    QPushButton:hover {
        background: #F8FAFC;
    }

    QPushButton#Danger {
        background: #FEE2E2;
        border: 1px solid #EF4444;
        color: #7F1D1D;
    }

    QPushButton#Primary {
        background: #DBEAFE;
        border: 1px solid #2563EB;
        color: #1E3A8A;
    }

    QPushButton#MenuButton {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        color: #111827;
        font-size: 22px;
        font-weight: 900;
        padding: 4px;
    }

    QPushButton#LiveSwitch {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        color: #111827;
        border-radius: 10px;
        padding: 10px 12px;
        font-size: 14px;
        font-weight: 800;
    }

    QPushButton#LiveSwitch:checked {
        background: #DCFCE7;
        border: 1px solid #22C55E;
        color: #166534;
    }

    QPushButton#ToggleSwitch {
        background: #E5E7EB;
        border: 1px solid #CBD5E1;
        color: #111827;
        border-radius: 10px;
        padding: 10px 12px;
        font-size: 14px;
        font-weight: 800;
        text-align: left;
    }

    QPushButton#ToggleSwitch:checked {
        background: #DBEAFE;
        border: 1px solid #2563EB;
        color: #1E3A8A;
    }

    QPushButton#Connected,
    QPushButton#Connected:disabled {
        background: #DCFCE7;
        border: 1px solid #16A34A;
        color: #14532D;
        font-weight: 800;
    }

    QComboBox,
    QLineEdit,
    QSpinBox,
    QDoubleSpinBox {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 7px;
        padding: 6px;
    }

    QTabBar::tab {
        background: #F9FAFB;
        border: 1px solid #CBD5E1;
        padding: 9px 16px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        margin-right: 2px;
    }

    QTabBar::tab:selected {
        background: #FFFFFF;
        font-weight: 700;
    }

    QSlider {
        background: transparent;
    }

    QSlider::groove:horizontal {
        height: 11px;
        background: #CBD5E1;
        border-radius: 6px;
    }

    QSlider::handle:horizontal {
        width: 28px;
        margin: -9px 0;
        border-radius: 14px;
        background: #2563EB;
        border: 1px solid #1D4ED8;
    }

    QSlider::groove:vertical {
        width: 7px;
        background: #CBD5E1;
        border-radius: 4px;
    }

    QSlider::handle:vertical {
        height: 18px;
        margin: 0 -6px;
        border-radius: 9px;
        background: #2563EB;
    }

    QRadioButton {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 9px;
        padding: 10px 12px;
        font-size: 15px;
        font-weight: 600;
        min-height: 24px;
    }

    QRadioButton:hover {
        background: #EEF2F7;
        border: 1px solid #94A3B8;
    }

    QRadioButton::indicator {
        width: 18px;
        height: 18px;
        margin-right: 10px;
    }

    QRadioButton::indicator:unchecked {
        border: 2px solid #94A3B8;
        border-radius: 9px;
        background: #FFFFFF;
    }

    QRadioButton::indicator:checked {
        border: 2px solid #60A5FA;
        border-radius: 9px;
        background: #2563EB;
    }

    QTableWidget#ValueTable {
        background: #FFFFFF;
        alternate-background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        gridline-color: #CBD5E1;
        color: #111827;
        font-size: 13px;
    }

    QTableWidget#ValueTable::item {
        background: #FFFFFF;
        padding: 3px 6px;
        border: none;
    }

    QTableWidget#ValueTable::item:selected,
    QTableWidget#ValueTable::item:selected:active,
    QTableWidget#ValueTable::item:selected:!active {
        background: #FFFFFF;
        color: #111827;
        border: none;
    }

    QTableWidget#ValueTable::item:focus {
        border: none;
        outline: none;
    }

    QMenu {
        background: #FFFFFF;
        color: #111827;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        padding: 4px;
    }

    QMenu::item {
        padding: 7px 18px;
        border-radius: 4px;
    }

    QMenu::item:selected {
        background: #DBEAFE;
    }

    QScrollArea {
        background: transparent;
        border: none;
    }

    QTableWidget#PinInfoTable {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        gridline-color: #E5E7EB;
        color: #111827;
        selection-background-color: #FFFFFF;
        selection-color: #111827;
        font-size: 13px;
    }

    QTableWidget#PinInfoTable::item {
        background: #FFFFFF;
        padding: 5px 8px;
        min-height: 28px;
        border: none;
    }

    QTableWidget#PinInfoTable QLineEdit {
        background: #FFFFFF;
        color: #111827;
        padding: 4px 6px;
        border: none;
    }

    QTableWidget#PinInfoTable::item:selected,
    QTableWidget#PinInfoTable::item:selected:active,
    QTableWidget#PinInfoTable::item:selected:!active {
        background: #FFFFFF;
        color: #111827;
        border: none;
    }

    QTableWidget#PinInfoTable::item:focus {
        border: none;
        outline: none;
    }

    QHeaderView::section {
        background: #F8FAFC;
        color: #111827;
        border: 1px solid #CBD5E1;
        padding: 8px 8px;
        font-weight: 700;
        min-height: 30px;
    }

    QCheckBox {
        background: transparent;
        spacing: 8px;
        padding: 4px 2px;
        border: none;
    }

    QCheckBox::indicator {
        width: 18px;
        height: 18px;
    }

    QCheckBox::indicator:unchecked {
        border: 2px solid #94A3B8;
        border-radius: 4px;
        background: #FFFFFF;
    }

    QCheckBox::indicator:checked {
        border: 2px solid #2563EB;
        border-radius: 4px;
        background: #DBEAFE;
    }
    """,
)

THEMES = {
    DARK_PRO_THEME.name: DARK_PRO_THEME,
    LIGHT_LAB_THEME.name: LIGHT_LAB_THEME,
}
