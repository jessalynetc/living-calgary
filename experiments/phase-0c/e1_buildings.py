"""E1: convert the City of Calgary Multipatch 3D buildings (Buildings_3D.gdb.zip) into the building schema the
engine bake reads (tools/bake/bake.py -> .geo/overture/building.parquet: id, height, num_floors, min_height,
roof_shape, roof_height, wkb (WGS84), name, subtype, class, has_parts, ds), clipped to --bbox.

Two outputs:
  building.parquet        one footprint per structure, height = max roof z - min perimeter ground z
  building_parts.parquet  (--parts) one footprint per roof plane, height = that plane's max z - ground z, so stepped
                          towers keep their tiers; the bake extrudes every footprint from the terrain, which is the
                          engine's existing behaviour (no engine change)
Heights are RELATIVE (metres above the structure's own GRD_ELEV_MIN_Z), so the vertical datum of the absolute
Multipatch z (CGVD28) cancels out; the engine places each base on its own terrain grid.
"""
import json, os, sys, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, shapely, duckdb
from shapely.geometry import Polygon
from osgeo import ogr, osr
import pyproj
ogr.UseExceptions()
p = bbox_args(__doc__); p.add_argument('--parts', action='store_true'); p.add_argument('--src-crs', default='layer', help="'layer' (declared WGS84 3TM) or e.g. EPSG:3776 (NAD83 3TM per metadata PDF)"); p.add_argument('--zip', default=None)
a = p.parse_args(); S, W, N, E = a.bbox
ZIP = a.zip or os.path.join(a.work, 'bld', 'Buildings_3D.gdb.zip')
OUT = os.path.join(a.work, 'e1'); os.makedirs(OUT, exist_ok=True)
t0 = time.time()
# layer CRS is declared "Calgary_3TM_WGS_1984_W114"; the metadata PDF says NAD83 3TM (EPSG:3776). Both use the same
# projection parameters; we transform with the layer's own declared CRS and report the NAD83 alternative separately.
ds = ogr.Open(f'/vsizip/{ZIP}/Buildings_3D.gdb'); lyr = ds.GetLayer(0)
srs = lyr.GetSpatialRef(); lyr_crs = pyproj.CRS.from_wkt(srs.ExportToWkt()) if a.src_crs == 'layer' else pyproj.CRS.from_user_input(a.src_crs)
to_ll = pyproj.Transformer.from_crs(lyr_crs, 4326, always_xy=True)
to_3tm = pyproj.Transformer.from_crs(4326, lyr_crs, always_xy=True)
xs, ys = zip(*[to_3tm.transform(lo, la) for lo, la in [(W, S), (W, N), (E, S), (E, N)]])
lyr.SetSpatialFilterRect(min(xs), min(ys), max(xs), max(ys))
bb_ll = shapely.box(W, S, E, N)
stats = collections.Counter(); reasons = collections.Counter(); rows = []; parts = []
h_all, g_all, r_all = [], [], []
for f in lyr:
    stats['read'] += 1
    if stats['read'] % 25000 == 0: print(f"progress {stats['read']} read, {stats['kept']} kept, {time.time() - t0:.0f} s", file=sys.stderr, flush=True)
    g = f.GetGeometryRef()
    sid, gmin, roofz = f.GetField('STRUCT_ID'), f.GetField('GRD_ELEV_MIN_Z'), f.GetField('ROOFTOP_ELEV_Z')
    if g is None or g.IsEmpty(): reasons['empty geometry'] += 1; continue
    faces = []
    try:
        sg = shapely.from_wkb(bytes(g.ExportToIsoWkb()))
    except Exception as e:
        reasons['unreadable geometry (%s)' % type(e).__name__] += 1; continue
    for pg in shapely.get_parts(sg):
        if pg.geom_type != 'Polygon' or not pg.has_z: continue
        pts = np.asarray(pg.exterior.coords)
        if pts.shape[0] >= 4: faces.append(pts)
    if not faces: reasons['no polygon faces'] += 1; continue
    zmax = max(fc[:, 2].max() for fc in faces); zmin = min(fc[:, 2].min() for fc in faces)
    # roof/horizontal-ish faces have non-zero 2D area; vertical walls collapse to slivers in plan
    flat = []
    for fc in faces:
        pl = Polygon(fc[:, :2])
        if not pl.is_valid: pl = shapely.make_valid(pl)
        if pl.area > 0.01: flat.append((pl, fc[:, 2].max()))
    if not flat: reasons['no non-vertical faces'] += 1; continue
    foot = shapely.union_all([pl for pl, _ in flat]).buffer(0)
    foot = shapely.make_valid(foot) if not foot.is_valid else foot
    foot = shapely.union_all([x for x in shapely.get_parts(foot) if x.geom_type == 'Polygon']) if foot.geom_type == 'GeometryCollection' else foot
    if foot.is_empty or foot.area < 0.5: reasons['footprint area < 0.5 m2'] += 1; continue
    # GRD_ELEV_MIN_Z carries a -32767 nodata sentinel on at least one citywide feature: treat as missing
    if gmin is not None and gmin < -1000: stats['ground_sentinel_-32767'] += 1; gmin = None
    base = gmin if gmin is not None else zmin
    if gmin is None: stats['ground_from_mesh_min'] += 1
    h = zmax - base
    if not (h > 0): reasons['non-positive height'] += 1; continue
    ll = shapely.transform(foot, lambda c: np.column_stack(to_ll.transform(c[:, 0], c[:, 1])))
    if not ll.centroid.within(bb_ll): reasons['centroid outside bbox (spatial-filter margin)'] += 1; continue
    stats['kept'] += 1
    if not ll.is_valid:
        stats['invalid_after_transform'] += 1
        ll = shapely.make_valid(ll)
        ll = shapely.union_all([x for x in shapely.get_parts(ll) if x.geom_type == 'Polygon'])
        if ll.is_empty or not ll.is_valid: reasons['invalid footprint not repairable'] += 1; stats['kept'] -= 1; continue
        stats['repaired_make_valid'] += 1
    h_all.append(h); g_all.append(base); r_all.append(zmax)
    rows.append((f'calgary3d:{sid}:{f.GetFID()}', round(h, 2), None, None, None, None, shapely.to_wkb(ll), None, None, None, False, 'City of Calgary 3D Buildings (OGL v2.1)',
                 base, zmax, f.GetField('STAGE'), int(sid) if sid is not None else None))
    if a.parts:
        # merge co-planar-height roof faces (within 0.5 m) into tiers
        tiers = collections.defaultdict(list)
        for pl, z in flat: tiers[round(z * 2) / 2].append(pl)
        for z, pls in tiers.items():
            tp = shapely.union_all(pls).buffer(0)
            if tp.area < 1: continue
            tl = shapely.transform(tp, lambda c: np.column_stack(to_ll.transform(c[:, 0], c[:, 1])))
            parts.append((f'calgary3d:{sid}:{f.GetFID()}:{z}', round(z - base, 2), None, None, None, None, shapely.to_wkb(tl), None, 'part', None, False, 'City of Calgary 3D Buildings (OGL v2.1)', base, z, None, int(sid) if sid is not None else None))
cols = 'id VARCHAR, height DOUBLE, num_floors INT, min_height DOUBLE, roof_shape VARCHAR, roof_height DOUBLE, wkb BLOB, name VARCHAR, subtype VARCHAR, class VARCHAR, has_parts BOOLEAN, ds VARCHAR, ground_z_cgvd28 DOUBLE, roof_z_cgvd28 DOUBLE, stage VARCHAR, struct_id BIGINT'
def write(path, data):
    """Bulk write: NDJSON (WKB as hex) -> DuckDB COPY to Parquet. executemany was O(minutes) per 100k rows."""
    names = [c.split()[0] for c in cols.split(', ')]
    tmp = path + '.ndjson'
    with open(tmp, 'w') as fh:
        for r in data:
            fh.write(json.dumps({k: (v.hex() if isinstance(v, (bytes, bytearray)) else v) for k, v in zip(names, r)}) + '\n')
    c = duckdb.connect()
    sel = ', '.join(f"from_hex(wkb) AS wkb" if n == 'wkb' else n for n in names)
    typed = '{' + ', '.join(f"'{c_.split()[0]}': '{'VARCHAR' if c_.split()[0] == 'wkb' else c_.split()[1]}'" for c_ in cols.split(', ')) + '}'
    c.execute(f"copy (select {sel} from read_json('{tmp}', format='newline_delimited', columns={typed})) to '{path}' (format parquet)")
    c.close(); os.remove(tmp)
write(os.path.join(OUT, 'building.parquet'), rows)
if a.parts: write(os.path.join(OUT, 'building_parts.parquet'), parts)
H, G, R = map(np.array, (h_all, g_all, r_all))
res = {'bbox': [S, W, N, E], 'layer': lyr.GetName(), 'layer_crs_name': lyr_crs.name, 'features_read_in_filter': stats['read'], 'kept': stats['kept'],
       'dropped': dict(reasons), 'invalid_after_transform': stats['invalid_after_transform'], 'repaired_make_valid': stats['repaired_make_valid'], 'ground_from_mesh_min': stats['ground_from_mesh_min'], 'ground_sentinel': stats['ground_sentinel_-32767'],
       'height_rel_m': {'min': float(H.min()), 'p50': float(np.median(H)), 'p99': float(np.percentile(H, 99)), 'max': float(H.max())},
       'ground_z_cgvd28': {'min': float(G.min()), 'max': float(G.max())}, 'roof_z_cgvd28': {'min': float(R.min()), 'max': float(R.max())},
       'parts': len(parts) if a.parts else None, 'seconds': round(time.time() - t0, 1),
       'out_bytes': {fn: os.path.getsize(os.path.join(OUT, fn)) for fn in os.listdir(OUT) if fn.endswith('.parquet')}}
json.dump(res, open(os.path.join(OUT, 'e1_result.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
