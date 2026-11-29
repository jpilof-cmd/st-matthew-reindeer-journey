import sys, json, base64, io
from collections import deque
import numpy as np
from PIL import Image

src, outdir = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(int)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
land = (R > 230) & (G > 205) & (B > 160) & (B < 235) & (R - B > 22)

def shift_or(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r: continue
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out

# ocean = flood fill of non-land from borders
nonland = ~land
ocean = np.zeros_like(land)
q = deque()
for x in range(W):
    for y in (0, H - 1):
        if nonland[y, x] and not ocean[y, x]: ocean[y, x] = True; q.append((y, x))
for y in range(H):
    for x in (0, W - 1):
        if nonland[y, x] and not ocean[y, x]: ocean[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < H and 0 <= nx < W and nonland[ny, nx] and not ocean[ny, nx]:
            ocean[ny, nx] = True; q.append((ny, nx))
L = ~ocean
# remove the grey menu button (top right) and anything tiny: keep components > 2000 px
L = shift_or(L, 4); L = ~shift_or(~L, 4)   # closing seals the hand-drawn line
lab = np.zeros(L.shape, int); comp = 0; sizes = {}
for y0 in range(H):
    for x0 in range(W):
        if L[y0, x0] and not lab[y0, x0]:
            comp += 1; lab[y0, x0] = comp; q = deque([(y0, x0)]); n = 0
            while q:
                y, x = q.popleft(); n += 1
                for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < H and 0 <= nx < W and L[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = comp; q.append((ny, nx))
            sizes[comp] = n
keep = [c for c, n in sizes.items() if n > 3000]
print('components', sorted(sizes.values())[-5:], 'keep', len(keep))
# drop the grey button if it survived (it sits at x>740,y<140)
L = np.isin(lab, keep)
L[:150, 730:] = False
# fill label holes (e.g. the '457' text on Hall Island touching its outline)
sub = L[60:260, 40:220]
sub = shift_or(sub, 9); sub = ~shift_or(~sub, 9)
L[60:260, 40:220] |= sub

# distance to coast (px) via BFS chamfer
INF = 10**9
dist = np.where(L, INF, 0).astype(np.int64)
q = deque()
ys, xs = np.nonzero(~L)
edge = []
for y, x in zip(ys, xs):
    pass
# multi-source: ocean pixels adjacent to land
border = (~L) & (shift_or(L, 1))
for y, x in zip(*np.nonzero(border)):
    q.append((y, x))
d = np.full(L.shape, -1.0); d[~L] = 0
step = [(1,0,10),(-1,0,10),(0,1,10),(0,-1,10),(1,1,14),(1,-1,14),(-1,1,14),(-1,-1,14)]
di = np.where(L, INF, 0).astype(np.int64)
import heapq
hq = [(0, int(y), int(x)) for y, x in q]
heapq.heapify(hq)
while hq:
    dd, y, x = heapq.heappop(hq)
    if dd > di[y, x]: continue
    for dy, dx, c in step:
        ny, nx = y + dy, x + dx
        if 0 <= ny < H and 0 <= nx < W and di[ny, nx] > dd + c:
            di[ny, nx] = dd + c; heapq.heappush(hq, (dd + c, ny, nx))
dist = di / 10.0  # px

# crop region
X0, X1, Y0, Y1 = 40, 800, 70, 770
GX, GY = 381, 351  # vertices
xs = np.linspace(X0, X1, GX); ys = np.linspace(Y0, Y1, GY)
def samp(a, x, y):
    x0 = np.clip(np.floor(x).astype(int), 0, W - 2); y0 = np.clip(np.floor(y).astype(int), 0, H - 2)
    fx = x - x0; fy = y - y0
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy) +
            a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)
XX, YY = np.meshgrid(xs, ys)
Lf = samp(L.astype(float), XX, YY)
D = samp(dist, XX, YY)

# elevation model (metres), from the map's spot heights
peaks = [  # x, y (image px), height m, radius px
    (234, 300, 365, 55), (462, 645, 457, 50), (114, 158, 457, 28),
    (560, 625, 300, 40), (250, 385, 230, 45), (215, 340, 260, 30),
    (640, 655, 200, 28), (700, 690, 110, 18), (300, 470, 90, 30), (420, 580, 150, 30)]
hp = np.zeros_like(XX)
for px, py, ph, pr in peaks:
    hp = np.maximum(hp, ph * np.exp(-(((XX - px) ** 2 + (YY - py) ** 2) / (2 * pr * pr))))
cliff = 12 + 22 * np.clip(D / 4.0, 0, 1) + 6 * np.clip(D / 15.0, 0, 1)
h = np.maximum(cliff, hp * np.clip(D / 5.0, 0, 1) + cliff * 0.3)
LAKES = [(332, 505, 16, 18), (382, 548, 14, 14), (515, 598, 12, 12)]
for lx, ly, lr, depth in LAKES:
    g = np.exp(-(((XX - lx) ** 2 + (YY - ly) ** 2) / (2 * lr * lr)))
    h -= (h - 8) * 0.75 * g
h = np.maximum(h, 4)
# ocean: negative depth ramps away from coast
oceanD = samp(np.where(L, 0, 1).astype(float), XX, YY)
landish = Lf > 0.5
H16 = np.where(landish, h, -8 - 20 * (1 - Lf))
# smooth coast transition using land fraction
H16 = np.where((Lf > 0.2) & (Lf < 0.8), (Lf - 0.5) * 40 + np.where(landish, 0, 0), H16)
# encode: value = (m + 60) * 100  -> uint16
enc = np.clip((H16 + 60) * 100, 0, 65535).astype(np.uint16)
rgb = np.zeros((GY, GX, 3), np.uint8)
rgb[..., 0] = enc >> 8; rgb[..., 1] = enc & 255; rgb[..., 2] = (Lf * 255).astype(np.uint8)
buf = io.BytesIO(); Image.fromarray(rgb, 'RGB').save(buf, 'PNG', optimize=True)
b64 = base64.b64encode(buf.getvalue()).decode()
print('png bytes', len(buf.getvalue()), 'maxh', H16.max(), 'minh', H16.min())
meta = dict(gx=GX, gy=GY, x0=X0, x1=X1, y0=Y0, y1=Y1)
open(outdir + '/terrain.b64', 'w').write(b64)
json.dump(meta, open(outdir + '/terrain.json', 'w'))
# preview
prev = np.clip((H16 + 20) / 480 * 255, 0, 255).astype(np.uint8)
Image.fromarray(prev).save(outdir + '/preview.png')
