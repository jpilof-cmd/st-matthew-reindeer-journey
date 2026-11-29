"""Build index.html: inject the island heightmap and world data into the game template.

Usage: python3 build.py            (uses data/terrain.b64 and data/world.json)
To rebuild the terrain from real data first: python3 tools/terrain_real.py
"""
import sys, pathlib
root = pathlib.Path(__file__).parent
b64 = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root / 'data/terrain.b64').read_text().strip()
world = (root / 'data/world.json').read_text().strip().replace('<', '\\u003c')
tpl = (root / 'src/game.template.html').read_text()
(root / 'index.html').write_text(tpl.replace('__TERRAIN__', b64).replace('__WORLD__', world))
print('wrote', root / 'index.html', len(tpl) + len(b64) + len(world), 'bytes')
