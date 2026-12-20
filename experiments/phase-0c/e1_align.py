"""E1b: footprint alignment check. Compares E1 3D-building footprints against the City's official 2D roof outlines
(Buildings, uc4c-6kbd; derived independently from aerial photography, +-15 cm stated) inside --bbox.
Reports match rate, IoU distribution and centroid offsets (metres, local equirectangular)."""
import json, os, sys, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, shapely, duckdb
_p = bbox_args(__doc__); _p.add_argument('--buildings', default=None); a = _p.parse_args(); S, W, N, E = a.bbox
out = os.path.join(a.work, 'e1', 'roof_outlines_uc4c.geojson')
if not os.path.exists(out):
    q = f"within_box(multipolygon,{N},{W},{S},{E})"
    url = 'https://data.calgary.ca/resource/uc4c-6kbd.geojson'
    subprocess.run(['curl', '-s', '-G', url, '--data-urlencode', f'$where={q}', '--data-urlencode', '$limit=200000', '-o', out], check=True)
    manifest_add({'id': 'calgary-roof-outlines-uc4c', 'source_url': url + '?$where=' + q, 'retrieved_utc': now(), 'bytes': os.path.getsize(out),
                  'sha256': sha256(out), 'licence': 'OGL - City of Calgary v2.1'})
ref = [shapely.geometry.shape(f['geometry']) for f in json.load(open(out))['features'] if f.get('geometry')]
c = duckdb.connect(); rows = c.execute(f"select wkb from '{a.buildings or os.path.join(a.work, 'e1', 'building.parquet')}'").fetchall()
bld = shapely.from_wkb([bytes(r[0]) for r in rows])
lat0 = (S + N) / 2; mx, my = 111320 * math.cos(math.radians(lat0)), 110574.0
loc = lambda g: shapely.transform(g, lambda c: np.column_stack(((c[:, 0] - W) * mx, (c[:, 1] - S) * my)))
ref = [loc(g) for g in ref]; bld = [loc(g) for g in bld]
ref = [g if g.is_valid else shapely.make_valid(g) for g in ref]
tree = shapely.STRtree(ref)
ious, offs, vec, unmatched = [], [], [], 0
for g in bld:
    hits = tree.query(g, predicate='intersects')
    if len(hits) == 0: unmatched += 1; continue
    best = max(hits, key=lambda j: shapely.area(shapely.intersection(g, ref[j])))
    r = ref[best]; inter = shapely.area(shapely.intersection(g, r)); uni = shapely.area(shapely.union(g, r))
    ious.append(inter / uni if uni else 0)
    offs.append(shapely.distance(g.centroid, r.centroid)); vec.append((r.centroid.x - g.centroid.x, r.centroid.y - g.centroid.y))
I, O = np.array(ious), np.array(offs)
pct = lambda v, q: float(np.percentile(v, q))
res = {'bbox': [S, W, N, E], 'footprints_3d': len(bld), 'roof_outlines_official': len(ref), 'matched': len(ious), 'unmatched_3d': unmatched,
       'match_rate': round(len(ious) / len(bld), 4),
       'iou': {'p10': pct(I, 10), 'p50': pct(I, 50), 'p90': pct(I, 90), 'share_ge_0.5': float((I >= .5).mean()), 'share_ge_0.8': float((I >= .8).mean())},
       'centroid_offset_m': {'p50': pct(O, 50), 'p90': pct(O, 90), 'p99': pct(O, 99), 'share_le_1m': float((O <= 1).mean()), 'share_le_2m': float((O <= 2).mean())},
       'median_shift_to_official_m': {'dx_east': float(np.median([v[0] for v in vec])), 'dy_north': float(np.median([v[1] for v in vec]))}, 'buildings_file': os.path.basename(a.buildings or 'building.parquet'),
       'note': 'Many-to-one/one-to-many splits between datasets lower IoU without implying misalignment; offsets measure centroid shift of best overlap.'}
json.dump(res, open(os.path.join(a.work, 'e1', 'e1_align_' + os.path.basename(a.buildings or 'building.parquet').replace('.parquet', '') + '.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
