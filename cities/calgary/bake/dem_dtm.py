"""ENG-09 (city-local): the City of Calgary 2 m LiDAR DEM (EPSG:3776, CGVD28) resampled onto the bake's 10 m ground
grid, written as ras/dtm10.npy. Cells the DEM does not cover are NaN, and tools/bake/fill_dtm.py then fills only those
from Terrarium tiles, exactly as it does for Boston's LiDAR. Each 10 m cell is the mean of the 2 m cells in it.
usage: dem_dtm.py DEM_3776.tif RAS_DIR      Also: dem_dtm.py --bbox  prints the grid's S W N E for the DEM fetch."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/bake'))
from geo import *
import numpy as np
N_END = (TY1 + 1) * TILE; w = int(round((TX1 - TX0 + 1) * TILE / 10)); h = int(round((TY1 - TY0 + 1) * TILE / 10))
if sys.argv[1] == '--bbox':
    lo, la = inv(np.array([GX0, GX0 + w * 10]), np.array([N_END - h * 10, N_END]))
    print(f'{la[0]:.5f} {lo[0]:.5f} {la[1]:.5f} {lo[1]:.5f}'); sys.exit()
import rasterio, pyproj
from scipy import ndimage
src, ras = sys.argv[1], sys.argv[2]; os.makedirs(ras, exist_ok=True)
with rasterio.open(src) as r:
    z = r.read(1, masked=True).astype('f8').filled(np.nan); T = ~r.transform
# mean of 2 m cells over each 10 m cell: smooth with a 5x5 box, then sample at the 10 m cell centres
ok = np.isfinite(z); zs = ndimage.uniform_filter(np.where(ok, z, 0), 5); ws = ndimage.uniform_filter(ok.astype('f8'), 5)
zm = np.where(ws > 0.5, zs / np.maximum(ws, 1e-9), np.nan)
xs = GX0 + (np.arange(w) + .5) * 10; ns = N_END - (np.arange(h) + .5) * 10
X, Nn = np.meshgrid(xs, ns); lon, lat = inv(X, Nn)
ex, ny = pyproj.Transformer.from_crs(4326, 3776, always_xy=True).transform(lon, lat)
c, rr = T * (ex, ny)
d = ndimage.map_coordinates(zm, [rr - .5, c - .5], order=1, mode='constant', cval=np.nan)
inside = (rr >= 0) & (c >= 0) & (rr < z.shape[0] - 1) & (c < z.shape[1] - 1); d[~inside] = np.nan
np.save(os.path.join(ras, 'dtm10.npy'), d.astype('f4'))
print('dtm10 from City DEM', d.shape, 'covered', round(float(np.isfinite(d).mean()), 3), 'min/max m', round(float(np.nanmin(d)), 1), round(float(np.nanmax(d)), 1), flush=True)
