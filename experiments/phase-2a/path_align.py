"""Phase 2A T2: river pathways vs water polygons and the City DEM. usage (CITY=calgary): path_align.py G_DIR OUT.json"""
import sys, os, json, pickle
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/bake'))
from geo import *
import shapely, numpy as np
G, out = sys.argv[1:3]
L = pickle.load(open(f'{G}/osm/layers.pkl', 'rb'))
W = shapely.union_all([g for g, k, n, s, td in L['water'] if k in ('river', 'pond') or n])
near = W.buffer(200)
d = np.load(f'{G}/ras/dtm10f.npy'); NE = (TY1 + 1) * TILE
def z(p): c = shapely.get_coordinates(p); i = ((NE - c[:, 1]) / 10).astype(int).clip(0, d.shape[0] - 1); j = ((c[:, 0] - GX0) / 10).astype(int).clip(0, d.shape[1] - 1); return d[i, j]
r = {}
for src, sel in (('osm', lambda t: t[1] == 8 and t[6] != 'Pathway (City of Calgary)'), ('city', lambda t: t[6] == 'Pathway (City of Calgary)')):
    segs = [t for t in L['road'] if sel(t) and t[0].intersects(near)]
    tot = sum(t[0].length for t in segs); wet = [(t[0].intersection(W).length, t[3]) for t in segs]
    inw = sum(1 for l, b in wet if l > 2 and not b); inl = sum(l for l, b in wet if not b)
    r[src] = {'segments_within_200m_of_river': len(segs), 'km': round(tot / 1000, 2), 'segments_with_gt2m_in_water_not_bridge': inw, 'km_in_water_not_bridge': round(inl / 1000, 3),
              'bridge_segments': sum(1 for t in segs if t[3])}
# ground: paths are draped on the height grid by the bake, so a non-bridge path cannot float; report DEM step along paths
steps = []
for t in [t for t in L['road'] if t[1] == 8 and t[0].intersects(near) and not t[3]]:
    s = shapely.segmentize(t[0], 10); zz = z(s)
    if len(zz) > 1: steps.append(float(np.abs(np.diff(zz)).max()))
r['dem_max_step_per_10m_along_paths_m'] = {'median': round(float(np.median(steps)), 2), 'p95': round(float(np.percentile(steps, 95)), 2)}
r['floating'] = 'none by construction: the bake drapes non-bridge paths on the height grid (bake.py profile())'
json.dump(r, open(out, 'w'), indent=1); print(json.dumps(r, indent=1))
