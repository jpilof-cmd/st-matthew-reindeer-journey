# St. Matthew: A Reindeer's Journey (browser prototype, v8)

**Play:** https://jpilof-cmd.github.io/st-matthew-reindeer-journey/ (GitHub Pages, once enabled)

A third-person open-world game set on St. Matthew Island, Alaska (Bering Sea). You play a reindeer calf born in spring 1945, the year after 29 reindeer were brought to the island. She grows up, leads the herd, and passes on what she learned to her daughter.

## Files
- `index.html` — the built game (one file; loads three.js r128 from cdnjs).
- `src/game.template.html` — the game source, with a `__TERRAIN__` placeholder.
- `data/st-matthew-map.jpg` — the map the coastline was traced from.
- `data/terrain.b64` — the generated heightmap (PNG, base64). Red+green = elevation in cm + 6000; blue = land fraction.
- `tools/terrain.py` — traces the coastline from the map image and builds the heightmap (spot heights 365 m and 457 m from the map).
- `build.py` — `python3 build.py data/terrain.b64` writes `index.html`.

## Rebuilding the terrain (real data, v5)
```
python3 tools/fetch_sources.py      # elevation tiles + OpenStreetMap features (Overture Maps)
python3 tools/terrain_real.py       # writes data/terrain.b64 and data/world.json
python3 build.py                    # writes index.html
```
`tools/terrain_from_map_v1.py` is the older version that traced the coastline from the map image.

## Scale
One grid cell is 150 m of real ground and 12 game units (the island is about 4.1 km long in game, 51 km in reality). Heights are real elevation in metres times 0.15 (about twice the true steepness, so cliffs and hills read clearly).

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

## Real island (v5)
- **Shape and land**: OpenStreetMap coastline for St. Matthew Island, Hall Island and Pinnacle Rock (via Overture Maps, ODbL).
- **Elevation**: AWS Terrain Tiles (USGS and other public elevation sources), peaks up to about 470 m.
- **Water**: 10 real lakes, ponds and lagoons (including the large lagoon) and 12 streams, all drinkable.
- **Names**: Glory of Russia Cape, Cape Upright, Peak Point, Lunda Head, Kittiwake Head, Bull Seal Point, Sugarloaf Mountain, Sarichef Strait, Cape Hall, Hall Island, Pinnacle Rock.
- **Wind and snow**: hard winds come from the north. Lee slopes are sheltered from storms but drift deep with snow (lichen harder to reach); exposed ridges are wind-scoured with thin snow (lichen easier to reach). This changes winter feeding in the herd simulation.
- **LORAN station**: Quonset huts, radio tower, fuel drums and crew in 1945-46; abandoned ruins after it closed on September 13, 1946. The published history says only "the southwest coast, within 0.4 km of a beach landing", so the in-game site is approximate.
- **Wildlife (scenery only)**: seabird colonies on the cliffs in spring to early autumn, arctic foxes (white in winter), singing voles, McKay's buntings, seals ashore in summer and autumn, walrus in winter and spring.
- **Weather**: Bering Sea summer fog; summer wildflowers in purples, pinks and blues.
- The herd simulation uses the main island only (reindeer never reached Hall Island).


## Steward and History modes (v6)
- **Steward mode** (default): how richly the herd feeds during the autumn rut (where the player leads it) sets next spring's calving rate, from about 4% on lean ridges to full calving on rich lowlands. Lichen regrows faster on ground not grazed that year. The herd stays close to its leader. The memory map has a lichen-health view. The yearly survey warns when the herd passes about 1,600, near the published long-term estimate of 1,670.
- **History mode**: the herd always calves fully, as the real one did.
- **The 1963-64 winter** is a record-snow winter in both modes (with "Historical winters" on). Bulls die more often in hard winters, and calves need bulls. In History mode the herd falls from about 2,900 to about 60 and, like the real herd (one infertile male left), never breeds again.
- After that winter, and in spring 1966, the survey compares the player's herd with the real one.

Simulated results (1945-1976):
| Strategy | 1963 | after 1963-64 | 1976 |
|---|---|---|---|
| History mode | ~2,900 | ~80 (real: 42 by 1966) | ~10, dying out |
| Steward, careless (rich autumns, never moving) | ~2,700 | ~1,150 | crashed again (~300) |
| Steward, adaptive (rich autumns while small, lean as it nears 1,600, moving) | ~1,650 | ~1,600 | ~1,550, lichen 64% |

## Period documentary look (v7)
Replaces the watercolour look. The scene is rendered with realistic colours, then passed through a 1960s-70s 16mm colour-film shader (`buildPost` / `renderFrame`): soft optics, halation, film contrast curve, slightly muted colour with warm highlights and cool shadows, lifted blacks, vignette, grain, dust, gate weave, flicker and optional TV scanlines. Season changes show documentary title cards. Menus use dark 1970s TV panels.
- Realism: textured and bump-mapped tundra (High detail), grass blades, basalt rocks, overcast cloud layer, dark Bering Sea with moving ripples, real seasonal tundra colours (olive summer, golden-russet autumn, white winter), reindeer with darker legs, pale belly, white rump and mane, velvet antlers in summer and polished in autumn.
- Settings: Picture detail (High/Medium/Low), Film grain and flicker, TV scanlines, Documentary title cards. Detail steps down automatically if the game runs below about 22 frames per second. A class link's "Lighter" picture option sets Medium detail and turns film effects off.

## Animated reindeer (v8)
- Models: Quaternius, "Ultimate Animated Animals" pack (Stag for adults, Deer for calves), **CC0 1.0 public domain** (`models/LICENSE-Quaternius.txt`). Converted to `models/reindeer.glb` and `models/calf.glb` by `tools/import_models.py`, keeping only the Walk, Gallop, Idle, Idle_2, Idle_Headlow and Eating animations.
- Recoloured as reindeer in the game: grey-brown coat, cream neck, belly and rump, dark hooves; calves reddish-brown. Both sexes carry antlers (smaller on cows); antlers grow through spring and summer in dark velvet, turn pale in autumn, and bulls shed theirs after the rut.
- Loaded with three.js GLTFLoader and SkeletonUtils (r128; copies in `vendor/`). If the models cannot load, the game falls back to the simple built-in shapes.

## Ground detail (v10)
Kept true to the real, treeless island (the owner chose realism over adding trees):
- **Tall sedge** in wet, rich lowlands and near water; **short tundra grass** elsewhere.
- **Dwarf willows** (Salix ovalifolia, S. fuscescens): low, twisted shrubs in sheltered and wet spots; green in summer, yellow then orange in autumn, bare in winter.
- **Rocks**: boulder fields, scattered basalt stones, some with orange crust lichen, and gravel on slopes and beaches.
- **Bare soil**: frost-boil patches on flat ground, plus more bare ground where grazing has stripped the lichen.
- **Driftwood**: weathered, silver-grey logs (some with root wads) and dried kelp along the beaches, carried in by the Bering Sea.
