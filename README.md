# St. Matthew: A Reindeer's Journey (browser prototype, v1)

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
