from aqt.qt import QWidget, QDialog, QVBoxLayout, QPainter, QColor, QPointF, QPolygonF


class CityView(QWidget):
    # Qt calls this whenever the widget needs drawing, I never call it myself
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setBrush(QColor(0, 200, 255))

        cx = self.width() / 2
        cy = self.height() / 2
        w = 80
        h = w / 2

        diamond = QPolygonF([
            QPointF(cx, cy - h / 2),
            QPointF(cx + w / 2, cy),
            QPointF(cx, cy + h / 2),
            QPointF(cx - w / 2, cy),
        ])
        painter.drawPolygon(diamond)

class CityWindow(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("City View")
        self.resize(600, 400)

        layout = QVBoxLayout(self)
        layout.addWidget(CityView())
        
        