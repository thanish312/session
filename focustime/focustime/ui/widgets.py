# focustime/ui/widgets.py
# Paste your entire CircularSlider class here. It is well-written and requires no changes.
# Make sure to import all necessary PySide6 modules at the top.
import math
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Signal, Qt, QPointF, QRectF, Property
from PySide6.QtGui import QPainter, QColor, QPen

class CircularSlider(QWidget):
    # ... (your full, unchanged CircularSlider class code) ...
    valueChanged = Signal(int)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self._value = 25; self._progress = 100; self.is_dragging = False; self.is_enabled = True
    def get_progress(self): return self._progress
    def set_progress(self, value): self._progress = value; self.update()
    progress = Property(float, get_progress, set_progress)
    def get_value(self): return self._value
    def set_value(self, value):
        self._value = max(0, min(60, value)); self.valueChanged.emit(self._value); self.update()
    value = Property(int, get_value, set_value)
    def paintEvent(self, event):
        side = min(self.width(), self.height()); painter = QPainter(self); painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(0, 0, side, side); rect.moveCenter(self.rect().center()); center = rect.center(); radius = side / 2 - 20
        pen = QPen(QColor("#3D3D3D"), 18, Qt.SolidLine); pen.setCapStyle(Qt.RoundCap); painter.setPen(pen)
        painter.drawArc(rect.adjusted(10, 10, -10, -10), 0, 360 * 16)
        if self.is_enabled:
            pen.setColor(QColor("#FFFFFF")); painter.setPen(pen)
            painter.drawArc(rect.adjusted(10, 10, -10, -10), 90 * 16, -self._value * 6 * 16)
            angle = self._value * 6 - 90; rads = math.radians(angle)
            handle_pos = QPointF(center.x() + radius * math.cos(rads), center.y() + radius * math.sin(rads))
            painter.setBrush(QColor("#FFFFFF")); painter.setPen(Qt.NoPen); painter.drawEllipse(handle_pos, 12, 12)
            painter.setBrush(QColor("#E53935")); painter.drawEllipse(handle_pos, 8, 8)
        else:
            pen.setColor(QColor("#E53935")); painter.setPen(pen)
            painter.drawArc(rect.adjusted(10, 10, -10, -10), 90 * 16, -self._progress * 3.6 * 16)
        pen.setColor(QColor("#555")); pen.setWidth(2); painter.setPen(pen)
        for i in range(12):
            painter.save(); painter.translate(center); painter.rotate(i * 30)
            painter.drawLine(int(radius - 5), 0, int(radius + 5), 0); painter.restore()
    def mousePressEvent(self, event):
        if not self.is_enabled: return
        if self.is_on_handle(event.position()): self.is_dragging = True; self.update_value_from_pos(event.position())
    def mouseMoveEvent(self, event):
        if self.is_dragging: self.update_value_from_pos(event.position())
    def mouseReleaseEvent(self, event): self.is_dragging = False
    def is_on_handle(self, pos):
        side = min(self.width(), self.height()); center = self.rect().center(); radius = side / 2 - 20; angle = self._value * 6 - 90
        rads = math.radians(angle); handle_pos = QPointF(center.x() + radius * math.cos(rads), center.y() + radius * math.sin(rads))
        dx = abs(pos.x() - handle_pos.x()); dy = abs(pos.y() - handle_pos.y()); return (dx + dy) < 20
    def update_value_from_pos(self, pos):
        center = self.rect().center(); angle = math.degrees(math.atan2(pos.y() - center.y(), pos.x() - center.x()))
        angle = (angle + 90 + 360) % 360; self.set_value(round(angle / 6))
