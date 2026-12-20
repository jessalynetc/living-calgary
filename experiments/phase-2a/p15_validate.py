"""Phase 2A T1: Plus 15 Bridges (fu7z-c7ar) technical validation against the City 3D buildings in the bake frame.
usage (CITY=calgary): p15_validate.py PLUS15.geojson BUILDING.parquet OUT.json"""
import json, sys, os, collections, statistics as st
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/bake'))
from geo import *
import shapely, duckdb, numpy as np
src, bld, out = sys.argv[1:4]
F = json.load(open(src))['features']
P = [(f['properties'], to_local(shapely.geometry.shape(f['geometry']))) for f in F]
inframe = [(p, g) for p, g in P if g.intersects(shapely.box(X0, N0, X1, N1))]
rows = duckdb.sql(f"select height, wkb from '{bld}'").fetchall()
B = shapely.from_wkb([bytes(r[1]) for r in rows]); B = shapely.transform(B, lambda c: np.column_stack(fwd(c[:, 0], c[:, 1]))); H = np.array([r[0] for r in rows], float)
T = shapely.STRtree(B)
def clr(p):
    try: return float(str(p.get('posted_clearance') or '').split()[0])
    except ValueError: return None
res = collections.Counter(); over = []; short = []; cl = []
DECK = 3.5  # ESTIMATE: enclosed walkway depth above its clearance
for p, g in inframe:
    c = clr(p); cl.append(c)
    near = T.query(g.buffer(1.0), predicate='intersects')
    hits = [j for j in near if B[j].intersection(g.buffer(1.0)).area > 0.5]
    res[{0: 'touches 0 buildings (floating)', 1: 'touches 1 building'}.get(len(hits), 'touches 2+ buildings')] += 1
    ov = sum(B[j].intersection(g).area for j in hits) / max(g.area, 1e-6); over.append(ov)
    top = (c or 4.6) + DECK
    if any(H[j] < top for j in hits): short.append(p.get('location'))
cv = [x for x in cl if x is not None]
r = {'features_total_downloaded': len(P), 'in_bake_frame': len(inframe), 'ends': dict(res),
     'share_of_footprint_inside_buildings': {'median': round(st.median(over), 2), 'gt_50pct': sum(o > .5 for o in over)},
     'posted_clearance_m': {'present': len(cv), 'missing': len(cl) - len(cv), 'min': min(cv), 'median': st.median(cv), 'max': max(cv)},
     'walkway_top_above_a_connected_roof_ESTIMATE_deck_3_5m': len(short), 'examples_short': short[:5]}
json.dump(r, open(out, 'w'), indent=1); print(json.dumps(r, indent=1))
