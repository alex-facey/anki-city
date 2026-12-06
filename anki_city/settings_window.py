from aqt import mw
from aqt.utils import qconnect
from aqt.qt import QFormLayout, QSpinBox, QPlainTextEdit, QCheckBox, QDialog, QLabel, QPushButton, QColorDialog, QColor

class SettingsWindow(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(400, 300) # make window larger
        layout = QFormLayout(self)

        # Batch size widget
        config = mw.addonManager.getConfig(__name__)
        self.batch_size = QSpinBox(self)
        self.batch_size.setRange(1, 100) # set the range of the batch sizes
        self.batch_size.setValue(config["batch_size"]) # set the default value of the batch size spinbox
        self.batch_help_label = QLabel("Earn 1 bonus building for every this many cards reviewed in a session", self)

        # Distraction list widget
        self.distraction_list = QPlainTextEdit(self)
        distractions = "\n".join(config["distractions"])
        self.distraction_list.setPlainText(distractions)
        self.help_label = QLabel("One per line, matches any window title containing this text", self)

        # Deep focus default widget
        # the session window is only built once, so this setting needs a restart to show up there
        self.deep_focus_default = QCheckBox("Start sessions with Deep Focus on (needs restart)", self)
        self.deep_focus_default.setChecked(config["deep_focus_default"])

        # Grid colour buttons, each button is filled with its current colour so you can see it
        # the picked colours are kept here until Save is pressed
        self.colors = {
            "tile_color": config.get("tile_color", "#0b1020"),
            "grid_line_color": config.get("grid_line_color", "#00c8ff"),
        }
        self.tile_color_button = QPushButton(self)
        self.grid_line_color_button = QPushButton(self)
        self.show_color(self.tile_color_button, self.colors["tile_color"])
        self.show_color(self.grid_line_color_button, self.colors["grid_line_color"])
        # lambda so each button tells pick_color which setting it belongs to
        qconnect(self.tile_color_button.clicked, lambda: self.pick_color("tile_color", self.tile_color_button))
        qconnect(self.grid_line_color_button.clicked, lambda: self.pick_color("grid_line_color", self.grid_line_color_button))

        # Save button
        self.save_button = QPushButton("Save", self)
        qconnect(self.save_button.clicked, self.save_settings)

        layout.addRow("Batch Size:",self.batch_size)
        layout.addRow(self.batch_help_label)
        layout.addRow("Distraction List:",self.distraction_list)
        layout.addRow(self.help_label)
        layout.addRow(self.deep_focus_default)
        layout.addRow("Tile Colour:", self.tile_color_button)
        layout.addRow("Grid Line Colour:", self.grid_line_color_button)
        layout.addRow(self.save_button)

    def show_color(self, button, color):
        button.setStyleSheet(f"background-color: {color};")

    def pick_color(self, setting, button):
        chosen = QColorDialog.getColor(QColor(self.colors[setting]), self, "Pick a colour")
        # isValid is False when the picker is cancelled, so keep the old colour then
        if chosen.isValid():
            self.colors[setting] = chosen.name()   # name() gives "#rrggbb", easy to store in config
            self.show_color(button, self.colors[setting])

    def save_settings(self):
            config = mw.addonManager.getConfig(__name__)
            batch_size = self.batch_size.value()
            distractions = self.distraction_list.toPlainText().split("\n")
            cleaned = []
            for distraction in distractions:
                   if distraction.strip() != "":
                        cleaned.append(distraction.strip())

            deep_focus = self.deep_focus_default.isChecked()

            config["batch_size"] = batch_size
            config["distractions"] = cleaned
            config["deep_focus_default"] = deep_focus
            config["tile_color"] = self.colors["tile_color"]
            config["grid_line_color"] = self.colors["grid_line_color"]

            mw.addonManager.writeConfig(__name__, config)
            self.close()