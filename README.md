# St. Matthew: A Reindeer's Journey (browser prototype, v3)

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
