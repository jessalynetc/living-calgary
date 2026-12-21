"""Structures the City 3D Buildings store as TIN meshes (Calgary Tower and three small ones in the frame), which the
Phase 0C converter drops because shapely cannot read TIN. Each mesh is cut into horizontal slices; consecutive slices
with a similar footprint become one part with min_height = its bottom and height = its top, so the bake (with
bake.json "min_height": true, engine E2) draws the shaft and the observation deck at their real heights. Only TIN
structures are touched (LC-051); every other building keeps its single footprint.

usage: tin_landmarks.py GDB_ZIP S W N E OUT_JSON   (rows in the bake's building columns, WGS84 WKB as hex)
"""
import sys, json
import numpy as np, shapely, pyproj
from shapely.geometry import MultiPoint
from osgeo import ogr
ogr.UseExceptions()

ZIP, S, W, N, E, OUT = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
STEP = 2.0          # slice spacing, m
SAME = 0.25         # a new part starts when the slice area changes by more than this fraction
ds = ogr.Open(f'/vsizip/{ZIP}/Buildings_3D.gdb'); lyr = ds.GetLayer(0)
crs = pyproj.CRS.from_wkt(lyr.GetSpatialRef().ExportToWkt())
fwd = pyproj.Transformer.from_crs(4326, crs, always_xy=True); back = pyproj.Transformer.from_crs(crs, 4326, always_xy=True)
x0, y0 = fwd.transform(W, S); x1, y1 = fwd.transform(E, N); lyr.SetSpatialFilterRect(x0, y0, x1, y1)

def triangles(g):
    out = []
    for i in range(g.GetGeometryCount()):
        t = g.GetGeometryRef(i)
        if t.GetGeometryName() != 'TIN': return None
        for j in range(t.GetGeometryCount()):
            r = t.GetGeometryRef(j).GetGeometryRef(0); p = np.array(r.GetPoints())[:3]
            if p.shape == (3, 3): out.append(p)
    return np.array(out)

def section(T, z):
    """Convex hull of where the mesh crosses the plane at height z."""
    pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        za, zb = T[:, a, 2], T[:, b, 2]; m = (np.minimum(za, zb) <= z) & (np.maximum(za, zb) > z) & (za != zb)
        f = (z - za[m]) / (zb[m] - za[m]); pts.append(T[m, a, :2] + (T[m, b, :2] - T[m, a, :2]) * f[:, None])
    p = np.concatenate(pts) if pts else np.zeros((0, 2))
    return MultiPoint(p).convex_hull if len(p) >= 3 else None

rows, rep = [], []
for f in lyr:
    g = f.GetGeometryRef()
    if g is None or g.GetGeometryName() != 'GEOMETRYCOLLECTION': continue
    T = triangles(g)
    if T is None or not len(T): continue
    sid, ground = f.GetField('STRUCT_ID'), f.GetField('GRD_ELEV_MIN_Z')
    zmin, zmax = float(T[:, :, 2].min()), float(T[:, :, 2].max()); ground = ground if ground and ground > -1000 else zmin
    parts, cur = [], None
    for z in np.arange(zmin + STEP / 2, zmax, STEP):
        sec = section(T, z)
        if sec is None or sec.geom_type != 'Polygon' or sec.area < 0.5: cur = None; continue
        if cur and abs(sec.area - cur['area']) <= SAME * max(cur['area'], 1):
            cur['top'] = z + STEP / 2; cur['geoms'].append(sec)
        else:
            cur = {'bot': z - STEP / 2, 'top': z + STEP / 2, 'area': sec.area, 'geoms': [sec]}; parts.append(cur)
    for k, p in enumerate(parts):
        foot = shapely.union_all(p['geoms']).convex_hull
        ll = shapely.transform(foot, lambda c: np.column_stack(back.transform(c[:, 0], c[:, 1])))
        lo, hi = max(0.0, p['bot'] - ground), min(zmax, p['top']) - ground
        if hi - lo < 1: continue
        rows.append({'id': f'calgary3d-tin:{sid}:{k}', 'struct_id': sid, 'height': round(hi, 2), 'min_height': round(lo, 2) if lo > 0.5 else None, 'wkb': ll.wkb_hex})
    rep.append({'struct_id': sid, 'triangles': int(len(T)), 'height_m': round(zmax - ground, 1), 'parts': [[round(max(0, p['bot'] - ground), 1), round(p['top'] - ground, 1), round(p['area'], 1)] for p in parts]})
json.dump({'rows': rows, 'report': rep}, open(OUT, 'w'))
for r in rep: print(r['struct_id'], r['triangles'], 'tri', r['height_m'], 'm', len(r['parts']), 'parts', r['parts'][:8])
