## Why

I've used Anki for school since first year, but I've always struggled to stick with it long term. What did work for me was the Forest focus app, where a virtual tree grows while you stay focused and your sessions build up into a forest. I figured a similar mechanic could help me stay consistent with Anki. I'm also making it public so other students who struggle to stick with Anki can use it too.

![City view](screenshots/city.png)

## Features 

- Turns Anki study sessions into a growing cyberpunk city
- Finishing a timed study session builds the city, with more cards reviewed meaning more buildings
- Distraction detection during study sessions: if a listed app (like Spotify or Discord) or site (like YouTube or Netflix) comes to the front, the session fails and you get a broken building in your city
- Customizable distraction list, so you choose what counts as a distraction
- Cyberpunk visual theme (neon, dark palette)

## What I Learned

- How Anki add-ons work: loading from `__init__.py`, adding a Tools menu with `QAction`, and reacting to Anki events with hooks like `reviewer_did_answer_card`
- Building windows with Qt: layouts, widgets, signals and slots, and using `QTimer` for a countdown that doesn't block Anki
- Drawing an isometric city with `QPainter`: turning grid positions into screen positions and drawing buildings back to front
- Detecting the front window on Windows with `ctypes` and the Win32 API to power deep focus mode
- Saving user data safely: per-profile JSON files so the city survives restarts and add-on updates, plus add-on config and a custom settings window
- Planning and shipping a project in small steps: a written plan, one commit per step, and publishing the add-on on AnkiWeb

My rough notes from each step are in [learningLog.md](learningLog.md).

## How to Run/Use
Windows only. Available on AnkiWeb: https://ankiweb.net/shared/info/138655194

1. In Anki, go to Tools > Add-ons > Get Add-ons...
2. Paste the code `138655194` and click OK
3. Restart Anki
4. Start a timed study session from Tools > Anki City > Start Session and review your cards to grow your city
