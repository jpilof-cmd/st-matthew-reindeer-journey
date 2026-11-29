"""Build the game terrain from real data.

Inputs (data/sources/):
  dem_z12.npy / dem_z12.txt  AWS Terrain Tiles (terrarium, zoom 12) stitched; values in metres.
  land.parquet / water.parquet  Overture Maps 2026-11-18 base theme (OpenStreetMap-derived) around the island.
Outputs (data/): terrain.b64 (PNG heightmap, base64) and world.json (grid, places, lakes, streams, station).

Run: python3 tools/terrain_real.py
"""
import json, math, base64, io, pathlib
import numpy as np
from PIL import Image
import pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import Point, Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
from shapely import prepared

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'data/sources', ROOT / 'data'
LON0, LON1, LAT0, LAT1 = -173.20, -172.15, 60.17, 60.73   # grid extent
CELL_M = 150.0                                           # real metres per grid cell
LATC, LONC = (LAT0 + LAT1) / 2, (LON0 + LON1) / 2
MX = 111320 * math.cos(math.radians(LATC)); MZ = 110574
def to_m(lon, lat): return ((lon - LONC) * MX, -(lat - LATC) * MZ)      # x east, z south
W_M, H_M = (LON1 - LON0) * MX, (LAT1 - LAT0) * MZ
GX, GY = int(W_M // CELL_M) + 1, int(H_M // CELL_M) + 1
X0, Z0 = -(GX - 1) / 2 * CELL_M, -(GY - 1) / 2 * CELL_M
def grid_of(xm, zm): return ((xm - X0) / CELL_M, (zm - Z0) / CELL_M)   # fractional grid index
print('grid', GX, GY, 'verts', GX * GY)

# ---------- OSM / Overture features ----------
land_rows = pq.read_table(SRC / 'land.parquet').to_pylist()
water_rows = pq.read_table(SRC / 'water.parquet').to_pylist()
def name(r): return ((r.get('names') or {}) or {}).get('primary')
def proj(g):
    from shapely.ops import transform
    return transform(lambda x, y, z=None: to_m(np.asarray(x), np.asarray(y)), g)
islands = [proj(wkb.loads(r['geometry'])) for r in land_rows
           if r['subtype'] == 'land' and r['class'] in ('island', 'islet', 'land') and wkb.loads(r['geometry']).geom_type in ('Polygon', 'MultiPolygon')]
LAND = unary_union(islands)
print('land km2', round(LAND.area / 1e6, 1))
lakes = []
for r in water_rows:
    g = wkb.loads(r['geometry'])
    if r['subtype'] in ('lake', 'water') and g.geom_type == 'Polygon':
        p = proj(g)
        if p.area > 2e4 and LAND.buffer(50).contains(p.representative_point()): lakes.append((p, r['class']))
streams = [proj(wkb.loads(r['geometry'])) for r in water_rows if r['subtype'] == 'stream']
named = []
for r in land_rows + water_rows:
    n = name(r); g = wkb.loads(r['geometry'])
    if n and r['subtype'] in ('physical',) and g.geom_type == 'Point': named.append((n, r['class'], to_m(g.x, g.y), r.get('elevation')))
cliffs = [proj(wkb.loads(r['geometry'])) for r in land_rows if r['class'] == 'cliff']

# ---------- land fraction (4x4 supersampling) ----------
PL = prepared.prep(LAND)
frac = np.zeros((GY, GX), np.float32)
ss = (np.arange(4) + .5) / 4 - .5
bb = LAND.bounds
for j in range(GY):
    zc = Z0 + j * CELL_M
    if zc < bb[1] - CELL_M or zc > bb[3] + CELL_M: continue
    for i in range(GX):
        xc = X0 + i * CELL_M
        if xc < bb[0] - CELL_M or xc > bb[2] + CELL_M: continue
        n = 0
        for a in ss:
            for b in ss:
                if PL.contains(Point(xc + a * CELL_M, zc + b * CELL_M)): n += 1
        frac[j, i] = n / 16
print('land cells', int((frac > .5).sum()))

# ---------- elevation from DEM (web mercator tiles) ----------
M = np.load(SRC / 'dem_z12.npy'); Z, TX0, TY0, TX1, TY1 = map(int, (SRC / 'dem_z12.txt').read_text().split())
def boxf(a, r):
    c = np.cumsum(np.cumsum(np.pad(a, ((r + 1, r), (r + 1, r)), mode='edge'), 0), 1)
    return (c[2*r+1:, 2*r+1:] - c[:-2*r-1, 2*r+1:] - c[2*r+1:, :-2*r-1] + c[:-2*r-1, :-2*r-1]) / (2*r+1)**2
Ms = boxf(M.astype(np.float64), 3)
def dem_at(lon, lat):
    n = 2 ** Z
    x = (lon + 180) / 360 * n; y = (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / math.pi) / 2 * n
    px = (x - TX0) * 256 - .5; py = (y - TY0) * 256 - .5
    i = np.clip(np.floor(px).astype(int), 0, Ms.shape[1] - 2); j = np.clip(np.floor(py).astype(int), 0, Ms.shape[0] - 2)
    fx = np.clip(px - i, 0, 1); fy = np.clip(py - j, 0, 1)
    return (Ms[j, i] * (1-fx) * (1-fy) + Ms[j, i+1] * fx * (1-fy) + Ms[j+1, i] * (1-fx) * fy + Ms[j+1, i+1] * fx * fy)
ii, jj = np.meshgrid(np.arange(GX), np.arange(GY))
xm = X0 + ii * CELL_M; zm = Z0 + jj * CELL_M
lon = xm / MX + LONC; lat = -zm / MZ + LATC
E = dem_at(lon, lat)

# distance to coast in cells (both sides), chamfer
import heapq
landm = frac > .5
def dist_from(mask):
    D = np.full(mask.shape, 1e9); hq = []
    edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    for j, i in zip(*np.nonzero(edge)): D[j, i] = 0; hq.append((0., j, i))
    heapq.heapify(hq)
    while hq:
        d, j, i = heapq.heappop(hq)
        if d > D[j, i]: continue
        for dj, di, c in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)):
            u, v = j + dj, i + di
            if 0 <= u < GY and 0 <= v < GX and d + c < D[u, v]: D[u, v] = d + c; heapq.heappush(hq, (d + c, u, v))
    return D
dsea = dist_from(~landm)   # for sea cells: distance to land
H = np.where(landm, np.maximum(E, 1.5 + 4 * np.clip(dist_from(landm) / 3, 0, 1)), -(3 + 14 * np.sqrt(np.clip(dsea, 0, 40))))
# coast: blend by fraction for a soft shoreline
H = np.where((frac > .05) & (frac < .95), (frac - .5) * 8 + np.where(landm, np.minimum(H, 6), 0), H)

# ---------- lakes: level + carve ----------
lake_out = []
for k, (p, cls) in enumerate(sorted(lakes, key=lambda t: -t[0].area)):
    pp = prepared.prep(p); inside = np.zeros((GY, GX), bool)
    b = p.bounds
    for j in range(max(0, int((b[1] - Z0) / CELL_M) - 1), min(GY, int((b[3] - Z0) / CELL_M) + 2)):
        for i in range(max(0, int((b[0] - X0) / CELL_M) - 1), min(GX, int((b[2] - X0) / CELL_M) + 2)):
            if pp.contains(Point(X0 + i * CELL_M, Z0 + j * CELL_M)): inside[j, i] = True
    ring = p.exterior.coords
    rim = [float(dem_at(x / MX + LONC, -z / MZ + LATC)) for x, z in list(ring)[::max(1, len(ring) // 40)]]
    level = max(1.2, float(np.percentile(rim, 20)) - .3)
    if inside.any(): H[inside] = np.minimum(H[inside], level - 4)
    simp = p.simplify(CELL_M * .35)
    lake_out.append({'name': 'The Lagoon' if (k == 0 and cls == 'lagoon') else None, 'cls': cls, 'level': round(level, 2),
                     'poly': [[round(grid_of(x, z)[0], 2), round(grid_of(x, z)[1], 2)] for x, z in simp.exterior.coords]})
print('lakes', len(lake_out), [(l['cls'], l['level']) for l in lake_out])

# ---------- encode heightmap ----------
enc = np.clip((H + 60) * 100, 0, 65535).astype(np.uint16)
rgb = np.zeros((GY, GX, 3), np.uint8); rgb[..., 0] = enc >> 8; rgb[..., 1] = enc & 255; rgb[..., 2] = (frac * 255).astype(np.uint8)
buf = io.BytesIO(); Image.fromarray(rgb, 'RGB').save(buf, 'PNG', optimize=True)
(OUT / 'terrain.b64').write_text(base64.b64encode(buf.getvalue()).decode())
print('png KB', len(buf.getvalue()) // 1024, 'max m', round(float(H.max()), 1))
prev = np.where(landm, np.clip(H, 0, 480) / 480 * 200 + 55, 0).astype(np.uint8)
Image.fromarray(prev).save(OUT / 'sources/terrain_preview.png')

# ---------- streams ----------
st_out = []
for s in streams:
    s2 = s.simplify(CELL_M * .3)
    if s2.length < CELL_M * 2: continue
    st_out.append([[round(grid_of(x, z)[0], 2), round(grid_of(x, z)[1], 2)] for x, z in s2.coords])

# ---------- named places ----------
TYPE = {'cape': 'cape', 'peak': 'peak', 'strait': 'far'}
places = []
for n, cls, (x, z), elev in named:
    gi, gj = grid_of(x, z)
    if not (0 <= gi < GX and 0 <= gj < GY): continue
    t = TYPE.get(cls, 'cape')
    if 'Hall Island' in n: n = 'Hall Island summit'; t = 'far'
    places.append({'name': n, 'type': t, 'gi': round(gi, 1), 'gj': round(gj, 1)})
for r in land_rows:
    n = name(r)
    if n in ('Hall Island', 'Pinnacle Rock'):
        c = proj(wkb.loads(r['geometry'])).representative_point(); gi, gj = grid_of(c.x, c.y)
        places.append({'name': n, 'type': 'far', 'gi': round(gi, 1), 'gj': round(gj, 1)})
# cliff lines (seabird colonies) as sample points
cliff_pts = []
for c in cliffs:
    for d in np.linspace(0, c.length, max(2, int(c.length // 600))):
        pnt = c.interpolate(d); gi, gj = grid_of(pnt.x, pnt.y); cliff_pts.append([round(gi, 1), round(gj, 1)])

# ---------- LORAN station: southwest coast, near a beach landing (exact site not published) ----------
# Choose a low, gentle coastal cell on the main island's southwest shore near the island's middle.
best = None
cx, cz = to_m(-172.80, 60.42)
for j in range(GY):
    for i in range(GX):
        if not landm[j, i] or frac[j, i] < .99: continue
        h = H[j, i]; d = dist_from_coast = None
        if h < 4 or h > 22: continue
        # within ~3 cells of the sea on the southwest side
        near_sea = (~landm[min(GY-1, j+3), max(0, i-3)]) or (~landm[min(GY-1, j+2), max(0, i-2)])
        if not near_sea: continue
        x, z = X0 + i * CELL_M, Z0 + j * CELL_M
        sl = abs(H[j, min(GX-1, i+1)] - H[j, max(0, i-1)]) + abs(H[min(GY-1, j+1), i] - H[max(0, j-1), i])
        score = math.hypot(x - cx, z - cz) / 1000 + sl * .3
        if best is None or score < best[0]: best = (score, i, j)
station = {'name': 'LORAN Station (approximate site)', 'type': 'station', 'gi': best[1], 'gj': best[2]}
print('station grid', best[1:], 'elev', round(float(H[best[2], best[1]]), 1))

world = {'gx': GX, 'gy': GY, 'cellM': CELL_M, 'lat': [LAT0, LAT1], 'lon': [LON0, LON1],
         'places': places + [station], 'lakes': lake_out, 'streams': st_out, 'cliffs': cliff_pts,
         'sources': ['AWS Terrain Tiles (terrarium z12)', 'Overture Maps 2026-11-18 base theme (OpenStreetMap contributors, ODbL)']}
(OUT / 'world.json').write_text(json.dumps(world, separators=(',', ':')))
print('places', len(places) + 1, 'streams', len(st_out), 'cliff pts', len(cliff_pts), 'world KB', len(json.dumps(world)) // 1024)
