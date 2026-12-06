## MVP

Start a timed study session, choose a building type, and review cards. If I finish, that building is placed automatically on a free square of my isometric city. For every batch of cards I review (the batch size is a setting, like 5, 10, or 50), I earn a bonus building of the same type. If I turn on deep focus mode and switch to a listed distraction (like Discord or YouTube), the session fails and I get a single broken building, with no bonus buildings. The city saves between restarts. For the MVP, buildings are placeholder shapes drawn in code, and the settings (distraction list and batch size) use Anki's default config editor, opened from Tools > Add-ons > Config.

## Phases

### Phase 1: Foundations
- [x] Step 1: Hello world add-on (menu item in Anki)
- [x] Step 2: Session timer (start button, countdown, building picker, deep focus toggle)

### Phase 2: Core loop
- [x] Step 3: Card counting and bonus buildings (count cards reviewed during a session, work out how many bonus buildings that earns from the batch size)
- [x] Step 4: Save data (store the city, including building type, working or broken, and cards reviewed, in a file outside the add-on folder)

### Phase 3: The city
- [x] Step 5: Isometric city (grid, a few placeholder building types, working and broken versions, automatic placement)

### Phase 4: Distraction detection (MVP complete)
- [x] Step 6: Detect the front window (Windows)
- [x] Step 7: Fail rule (with deep focus on, a listed distraction fails the session and places a broken building)

### Phase 5: Polish and release
- [x] Step 8: Custom settings window (batch size, distraction list, deep focus default) that opens from the Config button, plus help text explaining each setting within the window
- [ ] Step 9: Real building art, README screenshot or GIF, `.ankiaddon` file, AnkiWeb upload, review doc

## How I'm using AI

- Build the project plan.
- Teach me new concepts and assist as I write the code 
- Come up with feature ideas
- Build claude.md file 
- Everything art related, it generated SVG that turns into PNG files for the bulding art, added in the grid line colour options, got rid of the prior code for the Qpainter buildings, added building names, it also added the random building slot feature. (I still ahd it explain how it was doinge everything)

For every step:
1. AI Explains the concept before any code is written.
2. I write and/or copy the code in small pieces and ask questions about anything I don't understand.
3. I explain it back in my own words and reflect before moving on.
4. I write all my rough notes in `learningLog.md` 
5. Code comments explain the why, in my own words. The goal is that I can explain every file in this project without notes.

## Ideas after the MVP

- Week, month, and year views of the city
- Download a PNG picture of the city 
- Bigger bank of buildings in different styles (not just cyberpunk), grouped by style in the building dropdown so you can mix and match
- Style the session and settings windows
- Setting for where new buildings go: random free spot, first free spot (row by row), choose