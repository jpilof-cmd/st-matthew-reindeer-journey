"""Build index.html: inject the island heightmap into the game template."""
import sys, pathlib
root = pathlib.Path(__file__).parent
b64 = pathlib.Path(sys.argv[1]).read_text().strip()
tpl = (root / 'src/game.template.html').read_text()
(root / 'index.html').write_text(tpl.replace('__TERRAIN__', b64))
print('wrote', root / 'index.html', len(tpl) + len(b64), 'bytes')
