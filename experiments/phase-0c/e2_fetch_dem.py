"""E2a: fetch only the City 2 m LiDAR DEM ATS sections that intersect the bbox, via HTTP range reads into the
official zip (no full 1.59 GB download), and mosaic them to a GeoTIFF in EPSG:3776 (CGVD28 heights)."""
import json, os, sys, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from osgeo import gdal
import pyproj
gdal.UseExceptions(); gdal.SetConfigOption('CPL_VSIL_CURL_USE_HEAD', 'NO')
URL = ("https://data.calgary.ca/api/views/eink-tu9p/files/6eacea69-c7bf-487e-8c2d-f16768ffcda4"
       "?download=true&filename=Calgary_LIDAR_DEM_2022-2024_2m_split_by_ATS_Sections_csv_asc.zip")
a = bbox_args(__doc__).parse_args(); S, W, N, E = a.bbox
d = os.path.join(a.work, 'dem'); os.makedirs(d, exist_ok=True)
t = pyproj.Transformer.from_crs(4326, 3776, always_xy=True)
xs, ys = zip(*[t.transform(lo, la) for lo, la in [(W, S), (W, N), (E, S), (E, N)]])
x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
base = lambda: '/vsizip/{/vsicurl/' + signed(URL) + '}/'
B = base(); members = [m for m in gdal.ReadDirRecursive(B) if m.startswith(gdal.ReadDirRecursive(B)[0]) and 'ArcGrid' in m and m.endswith('.asc')]
idx_path = os.path.join(a.work, 'dem_header_index.json')
idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
def hdr(m):
    f = gdal.VSIFOpenL(B + m, 'rb'); h = gdal.VSIFReadL(1, 300, f).decode(); gdal.VSIFCloseL(f)
    kv = {l.split()[0].lower(): float(l.split()[1]) for l in h.splitlines()[:6] if len(l.split()) == 2}
    return m, [kv['xllcorner'], kv['yllcorner'], kv['xllcorner'] + kv['ncols'] * kv['cellsize'], kv['yllcorner'] + kv['nrows'] * kv['cellsize']]
todo = [m for m in members if m not in idx]
with cf.ThreadPoolExecutor(8) as ex:
    for m, e in ex.map(hdr, todo): idx[m] = e
json.dump(idx, open(idx_path, 'w'))
hits = [m for m, e in idx.items() if e[0] < x1 and e[2] > x0 and e[1] < y1 and e[3] > y0]
print('sections in archive', len(members), 'intersecting bbox', len(hits), flush=True)
def vcopy(src, dst):
    f = gdal.VSIFOpenL(src, 'rb'); o = open(dst, 'wb')
    while True:
        b = gdal.VSIFReadL(1, 1 << 22, f)
        if not b: break
        o.write(b)
    gdal.VSIFCloseL(f); o.close()
B = base(); fetched = 0; local = []
for m in sorted(hits):
    out = os.path.join(d, os.path.basename(m))
    if not os.path.exists(out):
        vcopy(B + m, out + '.part'); os.rename(out + '.part', out)
        prj = m[:-4] + '.prj'
        try: vcopy(B + prj, out[:-4] + '.prj')
        except Exception: pass
    local.append(out); fetched += os.path.getsize(out)
vrt = gdal.BuildVRT(os.path.join(d, 'mosaic.vrt'), local, outputSRS='EPSG:3776')
tif = os.path.join(a.work, 'dem_bbox_3776.tif')
gdal.Translate(tif, vrt, projWin=[x0, y1, x1, y0], creationOptions=['COMPRESS=DEFLATE', 'TILED=YES', 'PREDICTOR=3'], outputType=gdal.GDT_Float32)
vrt = None
st = gdal.Info(tif, format='json', stats=True)
print(json.dumps({'sections': len(hits), 'uncompressed_asc_bytes': fetched, 'tif_bytes': os.path.getsize(tif), 'size': st['size'],
                  'min': st['bands'][0].get('minimum'), 'max': st['bands'][0].get('maximum'), 'nodata': st['bands'][0].get('noDataValue')}))
manifest_add({'id': 'calgary-dem-2m-ats', 'source_url': URL, 'members': sorted(os.path.basename(m) for m in hits), 'retrieved_utc': now(),
              'bytes_uncompressed_members': fetched, 'derived_tif_sha256': sha256(tif), 'derived_tif_bytes': os.path.getsize(tif),
              'licence': 'OGL - City of Calgary v2.1 (portal); OPEN RISK: metadata PDF "All rights reserved" (LC-018)',
              'note': 'Range-read from the 1,593,508,367-byte zip; full archive NOT downloaded. Compressed bytes transferred not separately metered.'})
