"""E2b: terrain + vertical datum checks inside --bbox.
 1. Elevation range of the City DEM (CGVD28) and E1 building roofs against the engine's int16 limits
    (tools/bake/bake.py: terrain height.bin and building vertex z are int16 at Q = 16 per metre -> 2047.94 m max;
    building height attribute u1 -> 255 m max).
 2. Building base vs terrain: City DEM sampled on a 1 m ring just outside each E1 footprint, compared with the
    structure's GRD_ELEV_MIN_Z (3D dataset, LiDAR 2018/2020) -> distribution of offsets.
 3. City DEM vs AWS Terrarium z13 (the engine's default terrain, tools/bake/fill_dtm.py) on a 30 m grid.
"""
import io, json, math, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, shapely, duckdb, rasterio, pyproj
from rasterio.transform import rowcol
from PIL import Image
a = bbox_args(__doc__).parse_args(); S, W, N, E = a.bbox
t0 = time.time()
dem = rasterio.open(os.path.join(a.work, 'dem_bbox_3776.tif')); Z = dem.read(1, masked=True)
to3 = pyproj.Transformer.from_crs(4326, 3776, always_xy=True)
res = {'bbox': [S, W, N, E]}
LIM = 32767 / 16
rows = duckdb.connect().execute(f"select wkb, ground_z_cgvd28, roof_z_cgvd28, height from '{os.path.join(a.work, 'e1', 'building.parquet')}'").fetchall()
roof_max = max(r[2] for r in rows); hmax = max(r[3] for r in rows)
res['range'] = {'dem_min': float(Z.min()), 'dem_max': float(Z.max()), 'dem_nodata_cells': int(Z.mask.sum()), 'roof_max_abs': roof_max, 'height_rel_max': hmax,
                'int16_q16_ceiling_m': LIM, 'terrain_fits': bool(Z.max() < LIM), 'roof_vertices_fit': bool(roof_max < LIM), 'height_attr_u1_fits_255': bool(hmax <= 255),
                'headroom_m': LIM - roof_max}
def sample(xs, ys):
    r, c = rowcol(dem.transform, xs, ys); r, c = np.asarray(r), np.asarray(c)
    ok = (r >= 0) & (r < Z.shape[0]) & (c >= 0) & (c < Z.shape[1])
    out = np.full(len(xs), np.nan); v = Z[r[ok], c[ok]]; out[ok] = np.where(np.ma.getmaskarray(v), np.nan, np.ma.getdata(v)); return out
d_min, d_med = [], []
for wkb, gz, rz, h in rows:
    g = shapely.from_wkb(bytes(wkb)); g = shapely.transform(g, lambda c: np.column_stack(to3.transform(c[:, 0], c[:, 1])))
    ring = g.buffer(1.0).exterior if g.geom_type == 'Polygon' else g.buffer(1.0).convex_hull.exterior
    pts = [ring.interpolate(t) for t in np.arange(0, ring.length, 2.0)]
    if not pts: continue
    v = sample(np.array([p.x for p in pts]), np.array([p.y for p in pts])); v = v[~np.isnan(v)]
    if len(v) < 3: continue
    d_min.append(v.min() - gz); d_med.append(np.median(v) - gz)
D, M = np.array(d_min), np.array(d_med)
q = lambda v: {k: float(np.percentile(v, p)) for k, p in [('p01', 1), ('p05', 5), ('p25', 25), ('p50', 50), ('p75', 75), ('p95', 95), ('p99', 99)]}
res['base_vs_dem'] = {'n': len(D), 'definition': 'DEM(CGVD28, 2022/24) on 1 m outside ring minus GRD_ELEV_MIN_Z (3D, 2018/20); metres',
                      'ring_min_minus_grdmin': {**q(D), 'mean': float(D.mean()), 'std': float(D.std()), 'share_abs_le_0.3': float((abs(D) <= .3).mean()), 'share_abs_le_1': float((abs(D) <= 1).mean())},
                      'ring_median_minus_grdmin': {**q(M), 'mean': float(M.mean())},
                      'histogram_ring_min_minus_grdmin': {f'{lo:+.1f}..{lo + .5:+.1f}': int(((D >= lo) & (D < lo + .5)).sum()) for lo in np.arange(-3, 3, .5)},
                      'outside_pm3m': int((abs(D) > 3).sum())}
# Terrarium comparison
Zt = 13
def tile(lon, lat):
    n = 2 ** Zt; x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n; return x, y
x0, y0 = tile(W, N); x1, y1 = tile(E, S)
tdir = os.path.join(a.work, 'terrarium'); os.makedirs(tdir, exist_ok=True); fetched = 0; tiles = {}
for tx in range(int(x0), int(x1) + 1):
    for ty in range(int(y0), int(y1) + 1):
        p = os.path.join(tdir, f'{Zt}_{tx}_{ty}.png')
        if not os.path.exists(p):
            urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Zt}/{tx}/{ty}.png', p)
        fetched += os.path.getsize(p)
        im = np.asarray(Image.open(p).convert('RGB')).astype('f8'); tiles[(tx, ty)] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
lons, lats = np.meshgrid(np.linspace(W, E, 150), np.linspace(S, N, 120))
fx, fy = tile(lons.ravel(), lats.ravel()) if False else zip(*[tile(lo, la) for lo, la in zip(lons.ravel(), lats.ravel())])
tv = np.array([tiles[(int(x), int(y))][min(255, int((y % 1) * 256)), min(255, int((x % 1) * 256))] for x, y in zip(fx, fy)])
xs, ys = to3.transform(lons.ravel(), lats.ravel()); cv = sample(np.array(xs), np.array(ys))
ok = ~np.isnan(cv); dd = tv[ok] - cv[ok]
res['terrarium_vs_city_dem'] = {'zoom': Zt, 'tiles': len(tiles), 'bytes': fetched, 'samples': int(ok.sum()), 'diff_terrarium_minus_city_m': {**q(dd), 'mean': float(dd.mean()), 'std': float(dd.std())},
                                'note': 'Terrarium vertical reference is not stated per tile here; the difference mixes datum, resolution (~15 m at z13) and epoch.'}
res['seconds'] = round(time.time() - t0, 1)
manifest_add({'id': 'aws-terrarium-z13', 'source_url': 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{x}/{y}.png', 'tiles': sorted(f'{k[0]}/{k[1]}' for k in tiles),
              'retrieved_utc': now(), 'bytes': fetched, 'licence': 'Mapzen/AWS Terrain Tiles (attribution per source list; not re-reviewed in 0C)'})
json.dump(res, open(os.path.join(a.work, 'e2_result.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
