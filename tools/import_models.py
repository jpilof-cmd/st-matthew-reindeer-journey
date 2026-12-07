"""Convert the Quaternius 'Ultimate Animated Animals' Stag and Deer glTF files (CC0) into compact .glb files.

Usage: python3 tools/import_models.py <folder with Stag.gltf, Deer.gltf, License.txt>
Writes models/reindeer.glb (from Stag), models/calf.glb (from Deer) and models/LICENSE-Quaternius.txt.
Source: Quaternius, "Ultimate Animated Animals" pack, CC0 1.0 (public domain).
"""
import base64, json, struct, sys, pathlib, shutil
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(__file__).resolve().parent.parent / 'models'; out.mkdir(exist_ok=True)
KEEP = {'Walk', 'Gallop', 'Idle', 'Idle_2', 'Idle_Headlow', 'Eating'}
def prune(g, data):
    """Keep only the animations the game uses and repack the binary buffer with just what is referenced."""
    g['animations'] = [a for a in g.get('animations', []) if a.get('name') in KEEP]
    used = set()
    for m in g['meshes']:
        for pr in m['primitives']:
            used.update(pr['attributes'].values())
            if 'indices' in pr: used.add(pr['indices'])
            for t in pr.get('targets', []): used.update(t.values())
    for sk in g.get('skins', []):
        if 'inverseBindMatrices' in sk: used.add(sk['inverseBindMatrices'])
    for a in g['animations']:
        for smp in a['samplers']: used.update((smp['input'], smp['output']))
    used = sorted(used); amap = {o: n for n, o in enumerate(used)}
    views = sorted({g['accessors'][i]['bufferView'] for i in used}); vmap = {}
    out = bytearray(); new_views = []
    for v in views:
        bv = dict(g['bufferViews'][v]); start = bv.get('byteOffset', 0); chunk = data[start:start + bv['byteLength']]
        while len(out) % 4: out.append(0)
        bv['byteOffset'] = len(out); bv['buffer'] = 0; out += chunk; vmap[v] = len(new_views); new_views.append(bv)
    accs = []
    for o in used:
        a = dict(g['accessors'][o]); a['bufferView'] = vmap[a['bufferView']]; accs.append(a)
    g['accessors'] = accs; g['bufferViews'] = new_views
    for m in g['meshes']:
        for pr in m['primitives']:
            pr['attributes'] = {k: amap[v] for k, v in pr['attributes'].items()}
            if 'indices' in pr: pr['indices'] = amap[pr['indices']]
            if 'targets' in pr: pr['targets'] = [{k: amap[v] for k, v in t.items()} for t in pr['targets']]
    for sk in g.get('skins', []):
        if 'inverseBindMatrices' in sk: sk['inverseBindMatrices'] = amap[sk['inverseBindMatrices']]
    for a in g['animations']:
        for smp in a['samplers']: smp['input'] = amap[smp['input']]; smp['output'] = amap[smp['output']]
    return bytes(out)
def to_glb(gltf_path, glb_path):
    g = json.loads(gltf_path.read_text())
    assert len(g['buffers']) == 1
    uri = g['buffers'][0].pop('uri'); data = prune(g, base64.b64decode(uri.split(',', 1)[1]))
    g['buffers'][0]['byteLength'] = len(data)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * ((4 - len(j) % 4) % 4); data += b'\0' * ((4 - len(data) % 4) % 4)
    blob = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(data)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(data), 0x004E4942) + data
    glb_path.write_bytes(blob); print(glb_path.name, len(blob) // 1024, 'KB')
to_glb(src / 'Stag.gltf', out / 'reindeer.glb')
to_glb(src / 'Deer.gltf', out / 'calf.glb')
shutil.copy(src / 'License.txt', out / 'LICENSE-Quaternius.txt')
