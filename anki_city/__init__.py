# import the main necessary libraries that anki uses 
from aqt import mw, gui_hooks
from aqt.utils import qconnect
from aqt.qt import QAction
from .session_window import SessionWindow
from .city_window import CityWindow
from .settings_window import SettingsWindow

session_window = None
city_window = None

# redraws the city if it's open so new buildings show up without reopening the window
def refresh_city():
    if city_window is not None:
        city_window.view.update()

# registered on Anki's answer hook so I can count reviews later
def on_card_answered(reviewer, card, ease):
    if session_window is not None:
        session_window.record_answer()

# function that opens a new window when the user clicks the add on in the tools menu
def open_session_window():
    global session_window
    if session_window is None:
        session_window = SessionWindow(mw)
        qconnect(session_window.session_finished, refresh_city)

    session_window.show() # use show so Anki isn't locked and I can still study while the session window is open
    session_window.raise_()
    session_window.activateWindow() 

# function that opens the city window
def open_city_window():
    global city_window
    if city_window is None:
        city_window = CityWindow(mw)
    
    city_window.show()
    city_window.raise_()
    city_window.activateWindow()

# function that opens the settings window
def open_settings_window():
    settings_window = SettingsWindow(mw)
    settings_window.exec()
    # exec waits until the settings window closes, so redraw now in case the grid colours changed
    refresh_city()


mw.addonManager.setConfigAction(__name__, open_settings_window)

# group both items under one Anki City submenu inside Tools so they don't clutter the menu
city_menu = mw.form.menuTools.addMenu("Anki City")

# create a qaction action that is a command the user can use, its parent is the main mw window becuase if it wasnt attached then the action would be disregarded
action = QAction("Start Session", mw)

# connect the action to the function so upon click the function executes
# this is a signals and slot connection from qt
qconnect(action.triggered, open_session_window)

# add the action to the Anki City submenu
city_menu.addAction(action)

# city view menu item
city_action = QAction("View City", mw)
qconnect(city_action.triggered, open_city_window)
city_menu.addAction(city_action)

# register the hook
gui_hooks.reviewer_did_answer_card.append(on_card_answered)
