import os
from aqt import mw
from aqt.qt import QWidget, QDialog, QVBoxLayout, QPainter, QColor, QPointF, QPolygonF, QPixmap, QRectF
from .storage import list_buildings, grid_size_for

TILE_W = 80
TILE_H = 40
MAX_BUILDING_H = 120   # Neon Spire's tip reaches about this high above its tile, leave room so it isn't cut off

# the art is made at 4x game size so it stays sharp, so it gets shrunk by this much when drawn
ART_SCALE = 4
ART_W = 360 / ART_SCALE
ART_H = 600 / ART_SCALE
# where the tile centre sits inside every picture, this is what gets lined up with the grid
ART_ANCHOR_X = 180 / ART_SCALE
ART_ANCHOR_Y = 500 / ART_SCALE

# built from this file's location because the add-on folder can be anywhere on other people's PCs
IMAGES_DIR = os.path.join(os.path.dirname(__file__), "images")


class CityView(QWidget):
    def __init__(self):
        super().__init__()
        # load every picture once here, paintEvent runs way too often to read files every time
        # key is the file name without .png, like "nexus_tower" or "nexus_tower_broken"
        self.images = {}
        for file_name in os.listdir(IMAGES_DIR):
            if file_name.endswith(".png"):
                self.images[file_name[:-4]] = QPixmap(os.path.join(IMAGES_DIR, file_name))

    # Qt calls this whenever the widget needs drawing, I never call it myself
    def paintEvent(self, event):
        painter = QPainter(self)
        # without this the shrunk pictures look jagged
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        # Anki's default grey washes out the neon, so paint the whole view near-black first
        painter.fillRect(self.rect(), QColor("#05060d"))

        # read every time it draws so new colours from the settings window show up straight away
        # .get with a fallback in case the config was saved before these settings existed
        config = mw.addonManager.getConfig(__name__)
        painter.setBrush(QColor(config.get("tile_color", "#0b1020")))      # inside of each tile
        painter.setPen(QColor(config.get("grid_line_color", "#00c8ff")))   # tile outlines

        buildings = list_buildings()
        grid_size = grid_size_for(len(buildings))

        origin_x = self.width() / 2
        total_h = grid_size * TILE_H + MAX_BUILDING_H
        origin_y = (self.height() - total_h) / 2 + MAX_BUILDING_H + TILE_H / 2


        for row in range(grid_size):
            for col in range(grid_size):
                x = origin_x + (col - row) * TILE_W / 2
                y = origin_y + (col + row) * TILE_H / 2
                self.draw_tile(painter, x, y)

        # draw back to front (smaller row + col is further back) so front buildings cover the ones behind
        buildings.sort(key=lambda b: b["row"] + b["col"])

        for b in buildings:
            row, col = b["row"], b["col"]
            x = origin_x + (col - row) * TILE_W / 2
            y = origin_y + (col + row) * TILE_H / 2

            # "Nexus Tower" + broken -> "nexus_tower_broken", same naming the art script uses
            image_name = b["building"].lower().replace(" ", "_")
            if b["broken"]:
                image_name += "_broken"
            # skip names with no picture (like old saves from before a rename) instead of crashing
            if image_name not in self.images:
                continue
            target = QRectF(x - ART_ANCHOR_X, y - ART_ANCHOR_Y, ART_W, ART_H)
            painter.drawPixmap(target, self.images[image_name], QRectF(self.images[image_name].rect()))

    def draw_tile(self, painter, cx, cy):
        diamond = QPolygonF([
                    QPointF(cx, cy - TILE_H / 2),
                    QPointF(cx + TILE_W / 2, cy),
                    QPointF(cx, cy + TILE_H / 2),
                    QPointF(cx - TILE_W / 2, cy),
                ])
        
        painter.drawPolygon(diamond)



class CityWindow(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("City View")
        self.resize(600, 400)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        # kept on self so __init__.py can tell it to redraw when a session ends
        self.view = CityView()
        layout.addWidget(self.view)

        