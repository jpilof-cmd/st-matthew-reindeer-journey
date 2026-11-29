# St. Matthew: A Reindeer's Journey (browser prototype, v4)

**Play:** https://jpilof-cmd.github.io/st-matthew-reindeer-journey/ (GitHub Pages, once enabled)

A third-person open-world game set on St. Matthew Island, Alaska (Bering Sea). You play a reindeer calf born in spring 1945, the year after 29 reindeer were brought to the island. She grows up, leads the herd, and passes on what she learned to her daughter.

## Files
- `index.html` — the built game (one file; loads three.js r128 from cdnjs).
- `src/game.template.html` — the game source, with a `__TERRAIN__` placeholder.
- `data/st-matthew-map.jpg` — the map the coastline was traced from.
- `data/terrain.b64` — the generated heightmap (PNG, base64). Red+green = elevation in cm + 6000; blue = land fraction.
- `tools/terrain.py` — traces the coastline from the map image and builds the heightmap (spot heights 365 m and 457 m from the map).
- `build.py` — `python3 build.py data/terrain.b64` writes `index.html`.

## Rebuilding the terrain
```
python3 tools/terrain.py data/st-matthew-map.jpg data
python3 build.py data/terrain.b64
```

## Scale
1 map pixel = 6 world units (the island is about 4.5 km long in game, 51 km in reality). Heights are scaled by 0.15.

## Simulation notes
- No predators (true to the real island).
- Lichen regrows slowly (logistic, 25%/year at best). The sustainable herd is about 1,600, close to the published estimate of ~1,670.
- Winter types: ordinary, deep snow, ice crust. With "Historical winters" on, 1963–64 is deep snow.
- With no player intervention the herd booms and crashes in the 1960s, like the real one.

## Senses (v2)
Hold F (or the Senses button; tap to toggle on touch screens) to sense the island:
- **Smell**: scent trails drift toward the player from the best food patches, the nearest lake and family (mother or calf).
- **Hearing**: reindeer calls are panned to their real direction and leave ripples on the ground. A calf's mother calls when the calf strays. Surf is panned toward the shore. "Show sounds as ripples: Always" in Settings supports deaf and hard-of-hearing players.
- **Weather**: winter type is decided at the start of autumn and can be sensed late in autumn. Storms are felt about 50 seconds before they arrive, and the herd grows restless.
- **Memory**: ground the family line has walked glows gold; overgrazed lichen shows grey. Discovered places show as light columns. Memory fades slowly each year.

Default season length is now 3 minutes (1, 2, 3 or 5 in Settings).

## Storybook look (v3)
A soft, dreamy watercolour with thin lines, warm earthy colours and realistic reindeer, faded slightly like a memory of the past (the story takes place in 1944-1966).
- A full-screen shader pass (`buildPost` / `renderFrame` in the source) adds a hand-painted wobble, soft pigment bleeding, darker pigment at edges, a gentle glow, thin warm-brown ink outlines from the depth buffer, a faded sepia grade that keeps snow white, paper grain and colour washes, and edges that fade into the page.
- Warm earthy palette: ochre tundra, sage and russet grasses, sienna for eaten-down lichen, cream skies, muted teal sea.
- Menus and panels are cream paper with brown ink text.
- Settings > Watercolour look: On/Off, for older or slower devices.

## Classroom mode (v4), grades 3-8
Title screen > **For teachers**:
- **Set up a class**: grade band (3-5 or 6-8), years (6, 10 or 1945-1966), season length, tone and watercolour. Produces a class code such as `class-g35-y10-s45` and a class link (the game link plus `#` and the code). Students can also type the code on the title screen.
- **Lesson guide**: NGSS alignment (3-LS2-1, 3-LS4-3, 3-LS4-4, 4-LS1-2; MS-LS2-1, MS-LS2-4, MS-LS2-5), goals, vocabulary, before/during/after activities, discussion questions, extensions, accessibility and privacy notes. Can be saved as a text file or copied.
- **Class results**: paste students' results codes; shows a class summary, every student's herd on one chart, a table with each student's answers, and saves a CSV.

In a class session students enter a first name or nickname, the herd cannot die out completely (reindeer are added back, and the game says the real island had no such help), each field survey has a "Think about it" prompt, and the session ends with three reflection questions and a results code (`STM1.` + base64url JSON).

**Privacy:** nothing is sent or stored on a server. Results codes hold only the nickname, the herd's yearly numbers, autumn choices and the student's answers. Students hand them in through the school's own tools.

Also fixed in v4: natural season changes skipped a season (for example spring to autumn, or winter without the field survey).

## Hosting on GitHub Pages
`index.html` at the repository root is the whole game. `vendor/three.min.js` (three.js r128, MIT, see `vendor/three.LICENSE`) is a local copy used only on GitHub Pages when a school filter blocks cdnjs. `.nojekyll` makes Pages serve the files as they are. Class links point to the Pages address.
