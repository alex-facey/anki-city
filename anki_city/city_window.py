from aqt.qt import QWidget, QDialog, QVBoxLayout, QPainter, QColor, QPointF, QPolygonF
from .storage import list_buildings

TILE_W = 80
TILE_H = 40
MAX_BUILDING_H = 90   # tallest building

# map each building name to a color and height for drawing
BUILDING_STYLES = {
    "Nexus Tower":    (QColor(255, 0, 200), 70),
    "Arasaka Spire":  (QColor(255, 220, 0), 90),
    "Chrome Citadel": (QColor(0, 255, 140), 50),
}


class CityView(QWidget):
    # Qt calls this whenever the widget needs drawing, I never call it myself
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setBrush(QColor(0, 200, 255))
        buildings = list_buildings()
        
        grid_size = 6
        while grid_size * grid_size < len(buildings):
            grid_size += 1

        origin_x = self.width() / 2
        total_h = grid_size * TILE_H + MAX_BUILDING_H
        origin_y = (self.height() - total_h) / 2 + MAX_BUILDING_H + TILE_H / 2


        for row in range(grid_size):
            for col in range(grid_size):
                x = origin_x + (col - row) * TILE_W / 2
                y = origin_y + (col + row) * TILE_H / 2
                self.draw_tile(painter, x, y)

        for i, b in enumerate(buildings):
            row, col = divmod(i, grid_size)
            x = origin_x + (col - row) * TILE_W / 2
            y = origin_y + (col + row) * TILE_H / 2
            color, height = BUILDING_STYLES.get(b["building"], (QColor(150, 150, 150), 50))

            if b["broken"]:
                color = QColor(90, 90, 90)
                height = height * 0.5  # broken buildings are half height
            
            self.draw_building(painter, x, y, height, color)



    def draw_tile(self, painter, cx, cy):
        diamond = QPolygonF([
                    QPointF(cx, cy - TILE_H / 2),
                    QPointF(cx + TILE_W / 2, cy),
                    QPointF(cx, cy + TILE_H / 2),
                    QPointF(cx - TILE_W / 2, cy),
                ])
        
        painter.drawPolygon(diamond)

    # AI GENERATED
    def draw_building(self, painter, cx, cy, height, color):
        w = TILE_W * 0.6 / 2   # half the building's width
        h = TILE_H * 0.6 / 2   # half the building's depth

        # left face, darkest
        painter.setBrush(color.darker(160))
        painter.drawPolygon(QPolygonF([
            QPointF(cx - w, cy), QPointF(cx, cy + h),
            QPointF(cx, cy + h - height), QPointF(cx - w, cy - height),
        ]))

        # right face, a bit darker
        painter.setBrush(color.darker(120))
        painter.drawPolygon(QPolygonF([
            QPointF(cx + w, cy), QPointF(cx, cy + h),
            QPointF(cx, cy + h - height), QPointF(cx + w, cy - height),
        ]))

        # roof, full colour, a diamond lifted up by height
        painter.setBrush(color)
        painter.drawPolygon(QPolygonF([
            QPointF(cx, cy - h - height), QPointF(cx + w, cy - height),
            QPointF(cx, cy + h - height), QPointF(cx - w, cy - height),
        ]))



class CityWindow(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("City View")
        self.resize(600, 400)

        layout = QVBoxLayout(self)
        # kept on self so __init__.py can tell it to redraw when a session ends
        self.view = CityView()
        layout.addWidget(self.view)

        