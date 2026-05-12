"""
widgets.py

Shared lightweight widgets for the Continuum Robot V2 GUI.
"""

from __future__ import annotations

import math

from PySide6.QtCore import Qt, QRect, QSize, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractButton,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QDoubleSpinBox,
    QLineEdit,
    QSlider,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QVBoxLayout,
    QWidget,
)

from app.config import SERVO_HOME_US, SERVO_MAX_US, SERVO_MIN_US


class NoFocusItemDelegate(QStyledItemDelegate):
    """
    Table item delegate that suppresses the Qt focus rectangle.

    Cells remain editable/selectable, but Qt does not draw the extra
    focus box around text after clicking a cell. This prevents the
    colored text-box artifact in the Pin Assignments table.
    """

    def paint(self, painter, option, index) -> None:  # type: ignore[override]
        clean_option = QStyleOptionViewItem(option)
        clean_option.state &= ~QStyle.State_HasFocus
        super().paint(painter, clean_option, index)

    def createEditor(self, parent, option, index):  # type: ignore[override]
        """
        Create a non-clipped text editor for table cells.

        Some Qt styles make the default in-cell editor too short, which clips
        the top and bottom of characters while editing. This keeps edited text
        vertically readable without changing table behavior.
        """
        editor = super().createEditor(parent, option, index)
        if isinstance(editor, QLineEdit):
            editor.setMinimumHeight(28)
            editor.setFrame(False)
            editor.setStyleSheet("padding: 4px 6px; border: none;")
        return editor


class WheelSafeDoubleSpinBox(QDoubleSpinBox):
    """
    QDoubleSpinBox with predictable mouse-wheel direction.

    Wheel up increases the value and wheel down decreases it. This prevents
    platform/desktop scrolling preferences from making limit editing feel
    inverted inside the GUI.
    """

    def wheelEvent(self, event) -> None:  # type: ignore[override]
        delta = event.angleDelta().y()
        if delta == 0:
            event.ignore()
            return

        direction = 1 if delta > 0 else -1
        self.setValue(self.value() + direction * self.singleStep())
        event.accept()


class SwitchButton(QAbstractButton):
    """
    Compact slider-style ON/OFF switch with a text label.

    This is used for settings in the hamburger menu. It behaves like a normal
    checkable Qt button, so callers can use setChecked(), isChecked(), and the
    toggled(bool) signal, but it paints as a small slider switch instead of a
    square checkbox or full green command button.
    """

    def __init__(self, label: str, parent=None) -> None:
        super().__init__(parent)
        self._label = label
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(46)
        self.setObjectName("DrawerSwitch")

    def sizeHint(self) -> QSize:  # type: ignore[override]
        """
        Return a practical default size for the menu drawer.
        """
        return QSize(300, 48)

    def paintEvent(self, event) -> None:  # type: ignore[override]
        """
        Paint the label, ON/OFF text, and slider track/knob.
        """
        del event

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        rect = self.rect().adjusted(0, 0, -1, -1)
        checked = self.isChecked()
        enabled = self.isEnabled()

        # Do not paint a separate text-box background. The label area stays
        # visually blended with the menu panel; only the slider track is drawn.
        text_color = self.palette().color(self.foregroundRole())
        if text_color.lightness() < 80:
            sub_text = QColor("#64748B")
            track_off = QColor("#CBD5E1")
        else:
            sub_text = QColor("#9CA3AF")
            track_off = QColor("#64748B")

        track_on = QColor("#2563EB")
        knob = QColor("#F8FAFC")

        if not enabled:
            text_color = QColor("#6B7280")
            sub_text = QColor("#6B7280")
            track_on = QColor("#64748B")

        painter.setPen(text_color)
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(rect.adjusted(12, 4, -92, -18), Qt.AlignLeft | Qt.AlignVCenter, self._label)

        font.setBold(False)
        font.setPointSize(max(8, font.pointSize() - 1))
        painter.setFont(font)
        painter.setPen(sub_text)
        painter.drawText(rect.adjusted(12, 22, -92, -4), Qt.AlignLeft | Qt.AlignVCenter, "ON" if checked else "OFF")

        track_w = 56
        track_h = 26
        track_x = rect.right() - track_w - 12
        track_y = rect.center().y() - track_h // 2
        painter.setPen(Qt.NoPen)
        painter.setBrush(track_on if checked else track_off)
        painter.drawRoundedRect(track_x, track_y, track_w, track_h, track_h // 2, track_h // 2)

        knob_d = 20
        knob_x = track_x + track_w - knob_d - 3 if checked else track_x + 3
        knob_y = track_y + 3
        painter.setBrush(knob)
        painter.drawEllipse(knob_x, knob_y, knob_d, knob_d)

        painter.end()


class StatusCard(QFrame):
    """
    Compact title/value status card used by the System Rail.
    """

    def __init__(self, title: str, value: str = "--") -> None:
        super().__init__()
        self.setObjectName("Panel")

        self.title_label = QLabel(title.upper())
        self.title_label.setObjectName("CardTitle")

        self.value_label = QLabel(value)
        self.value_label.setObjectName("CardValue")
        self.value_label.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def set_value(self, value: str) -> None:
        """
        Update the displayed status value.
        """
        self.value_label.setText(value)


class SmallHeader(QFrame):
    """
    Simple title/subtitle block.
    """

    def __init__(self, title: str, subtitle: str = "") -> None:
        super().__init__()
        self.title_label = QLabel(title)
        self.title_label.setObjectName("Title")

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("SubTitle")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        layout.addWidget(self.title_label)
        if subtitle:
            layout.addWidget(self.subtitle_label)


class CenterMarkedSlider(QSlider):
    """
    QSlider with a subtle center dash painted over the groove.

    Used for both the Tip Target Z slider and PWM Console actuator sliders so
    the operator can identify the neutral/HOME position without a large visual
    marker. Mouse wheel direction is handled explicitly so wheel-up increases
    the value consistently on all platforms.

    The default Qt slider behavior only page-steps toward a clicked groove
    position. For operator control this widget jumps directly to the clicked
    point, and dragging across the groove continuously follows the pointer.
    """

    def __init__(self, orientation: Qt.Orientation) -> None:
        super().__init__(orientation)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

    def wheelEvent(self, event) -> None:  # type: ignore[override]
        """
        Make wheel behavior predictable: wheel up increases, wheel down decreases.
        """
        delta = event.angleDelta().y()
        if delta == 0:
            event.ignore()
            return

        step = max(1, int(self.pageStep() or self.singleStep() or 1))
        direction = 1 if delta > 0 else -1
        self.setValue(self.value() + direction * step)
        event.accept()

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        """
        Jump immediately to the clicked slider-groove position.
        """
        if event.button() == Qt.LeftButton:
            self._set_value_from_pointer(event.position().x(), event.position().y())
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        """
        Follow the pointer while dragging on the groove or handle.
        """
        if event.buttons() & Qt.LeftButton:
            self._set_value_from_pointer(event.position().x(), event.position().y())
            event.accept()
            return

        super().mouseMoveEvent(event)

    def _set_value_from_pointer(self, px: float, py: float) -> None:
        """
        Convert pointer position to the matching slider value.
        """
        if self.maximum() <= self.minimum():
            return

        if self.orientation() == Qt.Horizontal:
            # Horizontal sliders read left=min and right=max.
            span = max(1, self.width() - 1)
            pos = max(0, min(span, int(round(px))))
            value = QStyle.sliderValueFromPosition(
                self.minimum(),
                self.maximum(),
                pos,
                span,
                False,
            )
        else:
            # Vertical sliders should read bottom=min and top=max for the Z+/Z-
            # operator layout, so use an upside-down mapping.
            span = max(1, self.height() - 1)
            pos = max(0, min(span, int(round(py))))
            value = QStyle.sliderValueFromPosition(
                self.minimum(),
                self.maximum(),
                pos,
                span,
                True,
            )

        self.setValue(int(value))

    def paintEvent(self, event) -> None:  # type: ignore[override]
        """
        Paint the normal slider, then draw a subtle center tick on top.
        """
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        # Keep the HOME/center mark intentionally small and close to the
        # slider-groove color so it acts as a guide, not a dominant control.
        painter.setPen(QPen(QColor("#475569"), 1))

        if self.orientation() == Qt.Horizontal:
            x = self.width() // 2
            y = self.height() // 2
            painter.drawLine(x, y - 3, x, y + 3)
        else:
            x = self.width() // 2
            y = self.height() // 2
            painter.drawLine(x - 3, y, x + 3, y)

        painter.end()


class WorkspaceCanvas(QWidget):
    """
    Lightweight XY target workspace.

    The widget remains rectangular so it fits the operator-console layout, but
    the valid robot workspace is always drawn as a fixed circle inside it.

    Important behavior:
    - The target is stored as normalized coordinates in the range -1..+1.
    - The target is radially clamped so it cannot move outside the circle.
    - X/Y limit values never shrink, stretch, or distort the circle.
    - The canvas only shows X+/X-/Y+/Y- directions. Numeric PWM limits are
      configured in the hamburger menu and displayed in Target Values.
    """

    target_changed = Signal(float, float)

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(360, 240)
        self.setMouseTracking(True)

        self._x = 0.0
        self._y = 0.0
        self._x_min = -1.0
        self._x_max = 1.0
        self._y_min = -1.0
        self._y_max = 1.0
        self._free_move_enabled = False

    def set_axis_limits(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None:
        """
        Accept saved PWM limits without changing the canvas graphics.

        Numeric limits are no longer drawn on the circular workspace because the
        canvas should only show direction labels: X+/X-/Y+/Y-.
        """
        del x_min, x_max, y_min, y_max
        self.update()

    def set_free_move_enabled(self, enabled: bool) -> None:
        """
        Enable or disable square free-move mode for limit testing.

        When disabled, the target is constrained to the circular workspace and
        clicks outside the circle are ignored. When enabled, the target may move
        anywhere inside the rectangular canvas block so the operator can test
        mechanical limits before enabling the PWM safety deadlock.
        """
        self._free_move_enabled = bool(enabled)
        self.set_target(self._x, self._y, emit_signal=False)
        self.update()

    def set_target(self, x: float, y: float, emit_signal: bool = False) -> None:
        """
        Set target coordinates in normalized workspace units.
        """
        if self._free_move_enabled:
            self._x = max(-1.0, min(1.0, float(x)))
            self._y = max(-1.0, min(1.0, float(y)))
        else:
            self._x, self._y = self._clamp_to_circle(float(x), float(y))
        self.update()

        if emit_signal:
            self.target_changed.emit(self._x, self._y)

    def target(self) -> tuple[float, float]:
        """
        Return current normalized target.
        """
        return self._x, self._y

    def paintEvent(self, event) -> None:  # type: ignore[override]
        """
        Paint the rectangular block, fixed circular boundary, grid, and marker.
        """
        del event

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        outer_rect = self.rect().adjusted(12, 12, -12, -12)

        # Keep the rectangular operator-console block visible.
        painter.setPen(QPen(QColor("#334155"), 1))
        painter.setBrush(QColor("#0F172A"))
        painter.drawRoundedRect(outer_rect, 12, 12)

        circle_rect = self._circle_rect()
        center_x = circle_rect.center().x()
        center_y = circle_rect.center().y()
        radius = circle_rect.width() / 2.0

        # Draw a faint square grid behind the circular workspace so the canvas
        # still visually fills the rectangular panel.
        painter.setPen(QPen(QColor("#1E2A3D"), 1))
        for i in range(1, 4):
            x = outer_rect.left() + outer_rect.width() * i / 4
            y = outer_rect.top() + outer_rect.height() * i / 4
            painter.drawLine(int(x), outer_rect.top(), int(x), outer_rect.bottom())
            painter.drawLine(outer_rect.left(), int(y), outer_rect.right(), int(y))

        # Draw the fixed circular robot workspace boundary.
        painter.setPen(QPen(QColor("#64748B"), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(circle_rect)

        # Draw circular guide rings.
        painter.setPen(QPen(QColor("#253449"), 1))
        for scale in (0.25, 0.50, 0.75):
            r = radius * scale
            painter.drawEllipse(
                int(center_x - r),
                int(center_y - r),
                int(2 * r),
                int(2 * r),
            )

        # Draw main X/Y axes through the circle only.
        painter.setPen(QPen(QColor("#94A3B8"), 2))
        painter.drawLine(circle_rect.left(), center_y, circle_rect.right(), center_y)
        painter.drawLine(center_x, circle_rect.top(), center_x, circle_rect.bottom())

        # Draw diagonal guides for quick visual orientation.
        painter.setPen(QPen(QColor("#334155"), 1))
        diag = radius / math.sqrt(2.0)
        painter.drawLine(int(center_x - diag), int(center_y - diag), int(center_x + diag), int(center_y + diag))
        painter.drawLine(int(center_x - diag), int(center_y + diag), int(center_x + diag), int(center_y - diag))

        # Draw simple direction labels at the actual ends of the circular axes.
        painter.setPen(QPen(QColor("#CBD5E1"), 1))
        fm = painter.fontMetrics()
        x_axis_y = int(center_y - 6)
        painter.drawText(circle_rect.left() + 10, x_axis_y, "X-")
        painter.drawText(circle_rect.right() - fm.horizontalAdvance("X+") - 10, x_axis_y, "X+")
        painter.drawText(int(center_x + 10), circle_rect.top() + fm.height() + 6, "Y+")
        painter.drawText(int(center_x + 10), circle_rect.bottom() - 10, "Y-")

        # Draw target marker. Normal operation uses the circular workspace;
        # free-move/test mode uses the full rectangular canvas block.
        if self._free_move_enabled:
            marker_x = outer_rect.center().x() + self._x * (outer_rect.width() / 2.0)
            marker_y = outer_rect.center().y() - self._y * (outer_rect.height() / 2.0)
        else:
            marker_x = center_x + self._x * radius
            marker_y = center_y - self._y * radius

        painter.setPen(QPen(QColor("#60A5FA"), 2))
        painter.drawLine(center_x, center_y, int(marker_x), int(marker_y))

        painter.setPen(QPen(QColor("#93C5FD"), 2))
        painter.setBrush(QColor("#2563EB"))
        painter.drawEllipse(int(marker_x) - 9, int(marker_y) - 9, 18, 18)

        painter.end()

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        """
        Update target when the operator clicks the workspace.
        """
        self._update_from_mouse(event.position().x(), event.position().y())

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        """
        Update target while dragging with the left mouse button.
        """
        if event.buttons() & Qt.LeftButton:
            self._update_from_mouse(event.position().x(), event.position().y())

    def _circle_rect(self) -> QRect:
        """
        Return the largest practical square/circle area inside the canvas.
        """
        outer_rect = self.rect().adjusted(24, 24, -24, -24)
        side = min(outer_rect.width(), outer_rect.height())
        left = outer_rect.center().x() - side / 2.0
        top = outer_rect.center().y() - side / 2.0
        return QRect(int(left), int(top), int(side), int(side))

    def _update_from_mouse(self, px: float, py: float) -> None:
        """
        Convert mouse position to normalized target coordinates.

        In normal mode, clicks outside the circular workspace are ignored. In
        free-move mode, the full rectangular block is active for limit testing.
        """
        if self._free_move_enabled:
            outer_rect = self.rect().adjusted(12, 12, -12, -12)
            if not outer_rect.contains(int(px), int(py)):
                return
            x = (px - outer_rect.center().x()) / (outer_rect.width() / 2.0)
            y = -((py - outer_rect.center().y()) / (outer_rect.height() / 2.0))
            self.set_target(x, y, emit_signal=True)
            return

        circle_rect = self._circle_rect()
        radius = circle_rect.width() / 2.0

        x = (px - circle_rect.center().x()) / radius
        y = -((py - circle_rect.center().y()) / radius)

        if math.hypot(x, y) > 1.0:
            return

        self.set_target(x, y, emit_signal=True)

    @staticmethod
    def _clamp_to_circle(x: float, y: float) -> tuple[float, float]:
        """
        Clamp a normalized XY coordinate to the unit circle.
        """
        length = math.hypot(x, y)
        if length <= 1.0:
            return x, y

        if length <= 0.000001:
            return 0.0, 0.0

        return x / length, y / length


class ActuatorCard(QFrame):
    """
    One direct PWM actuator control card.
    """

    pulse_changed = Signal(int, int)

    def __init__(self, index: int) -> None:
        super().__init__()
        self.index = index
        self.setObjectName("Panel")

        self.title = QLabel(f"Actuator {index + 1}")
        self.title.setObjectName("CardTitle")

        self.pulse_label = QLabel(f"{SERVO_HOME_US} us")
        self.pulse_label.setObjectName("CardValue")

        self.slider = CenterMarkedSlider(Qt.Horizontal)
        self.slider.setRange(SERVO_MIN_US, SERVO_MAX_US)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(10)
        self.slider.setValue(SERVO_HOME_US)
        self.slider.setMinimumHeight(44)
        self.slider.setToolTip("Drag to set this actuator pulse width in microseconds.")

        self.min_button = QPushButton("MIN")
        self.home_button = QPushButton("HOME")
        self.max_button = QPushButton("MAX")

        button_row = QHBoxLayout()
        button_row.addWidget(self.min_button)
        button_row.addWidget(self.home_button)
        button_row.addWidget(self.max_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        layout.addWidget(self.title)
        layout.addWidget(self.pulse_label)
        layout.addWidget(self.slider)
        layout.addLayout(button_row)

        self.slider.valueChanged.connect(self._on_slider_changed)
        self.min_button.clicked.connect(lambda: self.set_pulse(self.slider.minimum()))
        self.home_button.clicked.connect(lambda: self.set_pulse(SERVO_HOME_US))
        self.max_button.clicked.connect(lambda: self.set_pulse(self.slider.maximum()))

    def set_pulse_range(self, minimum_us: int, maximum_us: int) -> None:
        """
        Set allowed slider range and clamp the current actuator pulse.
        """
        low = int(min(minimum_us, maximum_us))
        high = int(max(minimum_us, maximum_us))
        self.slider.setRange(low, high)
        self.set_pulse(self.slider.value())

    def pulse(self) -> int:
        """
        Return the current actuator pulse.
        """
        return int(self.slider.value())

    def set_pulse(self, pulse_us: int) -> None:
        """
        Set the actuator pulse value.
        """
        self.slider.setValue(max(SERVO_MIN_US, min(SERVO_MAX_US, int(pulse_us))))

    def _on_slider_changed(self, value: int) -> None:
        """
        Update display and notify parent panel.
        """
        self.pulse_label.setText(f"{int(value)} us")
        self.pulse_changed.emit(self.index, int(value))
