# import the main necessary libraries that anki uses 
from aqt import mw
from aqt.utils import showInfo, qconnect
from aqt.qt import QDialog, QSpinBox, QComboBox, QCheckBox, QPushButton, QFormLayout, QLabel, QTimer, pyqtSignal
from .storage import save_session, count_buildings
from .focus import get_front_window_title, is_distraction

# define a new class that is a window that will be opened when the user clicks the add on in the tools menu
class SessionWindow(QDialog):
    # my own signal so other code can react when a session ends without this window knowing about it
    session_finished = pyqtSignal()

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Anki City")
        self.resize(400, 300) # make window larger

        # session length widget
        self.session_length = QSpinBox(self)
        self.session_length.setRange(1, 120) # set the range of the spinbox
        self.session_length.setValue(30) # set the default value of the spinbox
        self.session_length.setSuffix(" minutes") # starts at 30 so plural is right at the start
        # the constructor only runs once, so the suffix needs to update every time the number changes
        qconnect(self.session_length.valueChanged, self.update_suffix)

        # building type widget
        self.building_type = QComboBox(self)
        self.building_type.addItems([
            "Nexus Tower", "Neon Spire", "Chrome Citadel", "Pulse Arcade", "Data Vault",
            "Holo Plaza", "Volt Hotel", "Synth Lab", "Glitch Market", "Orbit Relay",
        ]) # add items to the list of strings
        
        # deep focus checkbox widget
        self.deep_focus = QCheckBox("Deep Focus", self)
        config = mw.addonManager.getConfig(__name__)
        self.deep_focus.setChecked(config["deep_focus_default"])
        
        # start button widget
        self.start_button = QPushButton("Start Session", self)

        layout = QFormLayout(self)
        layout.addRow("Session Length:", self.session_length)
        layout.addRow("Building Type:", self.building_type)
        layout.addRow(self.deep_focus)
        layout.addRow(self.start_button)

        # connect start button clicked signal
        qconnect(self.start_button.clicked, self.start_session)

        # label for the time
        self.time_label = QLabel("Time Remaining: 00:00", self)
        layout.addRow(self.time_label)

        # use QTImr instead of a sleep loop as a loop would prevent ankis main event loop and crash the app
        self.timer = QTimer(self)
        self.timer.setInterval(1000)  # 1 second interval
        self.timer.timeout.connect(self.tick)

        # label for number of cards reviewed
        self.cards_label = QLabel("Cards Reviewed: 0", self)
        layout.addRow(self.cards_label)
        self.cards_reviewed = 0

        # label for count of buildings in city
        self.city_label = QLabel(f"Your city: {count_buildings()} buildings", self)
        layout.addRow(self.city_label)

    # Qt passes the new number in as value, so "1 minute" instead of "1 minutes"
    def update_suffix(self, value):
        if value == 1:
            self.session_length.setSuffix(" minute")
        else:
            self.session_length.setSuffix(" minutes")

    # start timer function, reads inputs at start so any changes dont effect already started session
    def start_session(self):
        config = mw.addonManager.getConfig(__name__)
        self.distractions = config["distractions"]
        self.batch_size = config["batch_size"]
        self.cards_reviewed = 0
        self.cards_label.setText("Cards Reviewed: 0")
        minutes = self.session_length.value()
        self.session_building = self.building_type.currentText()
        self.deep_focus_enabled = self.deep_focus.isChecked()

        # disable inputs to prevent changes during the session
        self.set_inputs_enabled(False)

        self.seconds_left = minutes * 60
        mins, secs = divmod(self.seconds_left, 60)
        self.time_label.setText(f"Time Remaining: {mins:02d}:{secs:02d}")
        self.timer.start()

    # runs once every second , updates the time label and check if its at 0 
    def tick(self):
        self.seconds_left -= 1
        mins, secs = divmod(self.seconds_left, 60)
        self.time_label.setText(f"Time Remaining: {mins:02d}:{secs:02d}")
        front_window = get_front_window_title()
        if self.deep_focus_enabled and is_distraction(front_window, self.distractions):
            self.fail_session()
            return 
        
        if self.seconds_left <= 0:
            self.finish_session() # call the finish session function to do any cleanup or final actions

    def finish_session(self):
        self.timer.stop()
        self.set_inputs_enabled(True)
        total_buildings = 1 + self.cards_reviewed // self.batch_size
        save_session(self.session_building, total_buildings,  self.cards_reviewed, broken=False)
        self.city_label.setText(f"Your city: {count_buildings()} buildings")
        self.session_finished.emit()

        showInfo(f"Session complete! You reviewed {self.cards_reviewed} cards and built {total_buildings} {self.session_building}{'s' if total_buildings != 1 else ''}")

    def fail_session(self):
        self.timer.stop()
        self.set_inputs_enabled(True)
        self.time_label.setText("Session failed")
        save_session(self.session_building, 1,  self.cards_reviewed, broken=True)
        self.city_label.setText(f"Your city: {count_buildings()} buildings")
        self.session_finished.emit()

        showInfo(f"Session Failed, You reviewed {self.cards_reviewed} cards and only built 1 broken {self.session_building}")

    # counts every answer including Again, so there's never a reason to grade a card dishonestly to earn more
    def record_answer(self):
        if self.timer.isActive():
            self.cards_reviewed += 1
            self.cards_label.setText(f"Cards Reviewed: {self.cards_reviewed}")


    #helper functions
    def set_inputs_enabled(self, enabled):
        self.session_length.setEnabled(enabled)
        self.building_type.setEnabled(enabled)
        self.deep_focus.setEnabled(enabled)
        self.start_button.setEnabled(enabled)