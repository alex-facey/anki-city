import json
import os
import random

from aqt import mw
from datetime import datetime

MIN_GRID = 6   # the city starts as a 6x6 grid and only grows once every slot is full


# smallest square grid that fits this many buildings, never smaller than MIN_GRID
def grid_size_for(count):
    size = MIN_GRID
    while size * size < count:
        size += 1
    return size


# every (row, col) that already has a building on it
def taken_slots(data):
    taken = set()
    for session in data["sessions"]:
        for row, col in session["slots"]:
            taken.add((row, col))
    return taken


# saves from before random placement have no "slots", so give them the spots they used to have
# (filled in order, row by row) so they don't move; they get written to the file on the next save
def _give_old_buildings_slots(data):
    size = grid_size_for(sum(session["count"] for session in data["sessions"]))
    position = 0
    for session in data["sessions"]:
        if "slots" not in session:
            session["slots"] = [list(divmod(position + n, size)) for n in range(session["count"])]
        position += session["count"]

# saved in the profile folder so it survives add-on updates, stays out of my repo, and each profile gets its own city
def _save_path():
    folder = mw.pm.profileFolder()
    return os.path.join(folder, "anki_city.json")

# first session ever has no file yet, so start with an empty city instead of crashing
def load_city():
    path = _save_path()
    if not os.path.exists(path):
        return {"sessions": []}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    _give_old_buildings_slots(data)
    return data

# loads everything first because opening with "w" replaces the whole file
def save_session(building_type, total_buildings, cards_reviewed, broken):
    data = load_city()

    # pick the random spots now and save them, if they were picked while drawing
    # every building would jump around each time the window repaints
    taken = taken_slots(data)
    size = grid_size_for(len(taken) + total_buildings)   # grows the grid if the new buildings won't fit
    free = []
    for row in range(size):
        for col in range(size):
            if (row, col) not in taken:
                free.append([row, col])
    slots = random.sample(free, total_buildings)   # sample never picks the same spot twice

    data["sessions"].append({
        "building": building_type,
        "count": total_buildings,
        "slots": slots,
        "broken": broken,
        "cards": cards_reviewed,
        "finished_at": datetime.now().isoformat(timespec="seconds"),
    })
    with open(_save_path(), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def count_buildings():
    data = load_city()

    count = 0
    for session in data["sessions"]:
       count += session["count"]

    return count

def list_buildings():
    data = load_city()

    buildings = []
    for session in data["sessions"]:
        for row, col in session["slots"]:
            buildings.append({"building": session["building"], "broken": session["broken"], "row": row, "col": col})
    
    return buildings
