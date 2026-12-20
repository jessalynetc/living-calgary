"""E1c: compatibility check. Runs the exact building query from tools/bake/bake.py (line ~394) against the E1 output and
decodes WKB the same way, without importing bake.py (which needs a city pack). No engine files are modified."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import duckdb, shapely, numpy as np
a = bbox_args(__doc__).parse_args()
src = open(os.path.join(HERE, '..', '..', 'tools', 'bake', 'bake.py')).read()
q = re.search(r'rows = con\.execute\(f"(select height[^"]+)"\)', src).group(1)
out = {}
for fn in ('building.parquet', 'building_parts.parquet'):
    p = os.path.join(a.work, 'e1', fn)
    if not os.path.exists(p): continue
    sql = q.replace("{GEO}/overture/building.parquet", p)
    rows = duckdb.connect().execute(sql).fetchall()
    g = shapely.from_wkb([bytes(r[8]) for r in rows])
    out[fn] = {'query': sql.replace(p, '<file>'), 'rows': len(rows), 'wkb_decoded': int((~shapely.is_missing(g)).sum()), 'valid': int(shapely.is_valid(g).sum()),
               'polygonal': int(np.isin(shapely.get_type_id(g), [3, 6]).sum()), 'area_lt_12m2_skipped_by_bake': int((shapely.area(shapely.transform(g, lambda c: c * [70000, 111000])) < 12).sum()),
               'height_gt_2': int(sum(1 for r in rows if r[0] and r[0] > 2))}
json.dump(out, open(os.path.join(a.work, 'e1', 'e1_engine_read.json'), 'w'), indent=1); print(json.dumps(out, indent=1))
