"""Download the real-world source data for St. Matthew Island into data/sources/.

1. Elevation: AWS Terrain Tiles (terrarium PNG, zoom 12), stitched into dem_z12.npy (metres).
   https://registry.opendata.aws/terrain-tiles/  (public, no key)
2. Land, lakes, streams, cliffs and place names: Overture Maps base theme (OpenStreetMap-derived, ODbL).
   s3://overturemaps-us-west-2/release/<release>/theme=base/type=land|water  (public, anonymous)

Requires: numpy, pillow, pyarrow.   Then run: python3 tools/terrain_real.py && python3 build.py
"""
import math, os, sys, pathlib, urllib.request
import numpy as np
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data/sources'; OUT.mkdir(parents=True, exist_ok=True)
RELEASE = sys.argv[1] if len(sys.argv) > 1 else '2026-11-18.0'
LON0, LON1, LAT0, LAT1, Z = -173.25, -172.05, 60.22, 60.78, 12
def tile(lon, lat):
    n = 2 ** Z; return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
tx0, ty0 = map(int, tile(LON0, LAT1)); tx1, ty1 = map(int, tile(LON1, LAT0))
M = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
for tx in range(tx0, tx1 + 1):
    for ty in range(ty0, ty1 + 1):
        with urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png') as r:
            a = np.asarray(Image.open(r).convert('RGB')).astype(np.float32)
        M[(ty-ty0)*256:(ty-ty0+1)*256, (tx-tx0)*256:(tx-tx0+1)*256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
np.save(OUT / 'dem_z12.npy', M); (OUT / 'dem_z12.txt').write_text(f'{Z} {tx0} {ty0} {tx1} {ty1}')
print('elevation tiles', (tx1 - tx0 + 1) * (ty1 - ty0 + 1))
import pyarrow.dataset as ds, pyarrow.fs as pfs, pyarrow.compute as pc, pyarrow.parquet as pq
fs = pfs.S3FileSystem(anonymous=True, region='us-west-2')
for typ in ('land', 'water'):
    d = ds.dataset(f'overturemaps-us-west-2/release/{RELEASE}/theme=base/type={typ}/', filesystem=fs, format='parquet')
    f = (pc.field('bbox', 'xmin') < -172.0) & (pc.field('bbox', 'xmax') > -173.35) & (pc.field('bbox', 'ymin') < 60.85) & (pc.field('bbox', 'ymax') > 60.15)
    cols = [c for c in ['id', 'subtype', 'class', 'names', 'geometry', 'bbox', 'elevation'] if c in d.schema.names]
    pq.write_table(d.to_table(filter=f, columns=cols), OUT / f'{typ}.parquet'); print(typ, 'saved')
