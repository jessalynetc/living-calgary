"""OpenStreetMap data for the baked area, read from the OSM editing API (www.openstreetmap.org/api/0.6/map) in
small bbox tiles and merged into one .osm.pbf for tools/bake/osm_extract.py. Used in place of a Geofabrik extract,
whose host this environment does not allow. Only fit for a small area (Downtown + Beltline): the API serves at most
50,000 nodes per call and is not meant for bulk use. Data (c) OpenStreetMap contributors, ODbL.
usage: osm_api.py OUT.osm.pbf  (bounds from cities/$CITY/city.json plus osm_extract's 0.015 deg pad)"""
import os, sys, time, math, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/bake'))
from geo import S, W, N, E
import osmium
out = sys.argv[1]; PAD = 0.015; STEP = 0.016
s, w, n, e = S - PAD, W - PAD, N + PAD, E + PAD
tmp = out + '.tiles'; os.makedirs(tmp, exist_ok=True)
def fetch(s, w, n, e, depth=0):
    f = os.path.join(tmp, f'{s:.5f}_{w:.5f}_{n:.5f}_{e:.5f}.osm')
    if os.path.exists(f) and os.path.getsize(f) > 0: return [f]
    u = f'https://www.openstreetmap.org/api/0.6/map?bbox={w:.5f},{s:.5f},{e:.5f},{n:.5f}'
    req = urllib.request.Request(u, headers={'User-Agent': 'living-city-bake/0.1 (small one-off bbox export)'})
    try: b = urllib.request.urlopen(req, timeout=180).read()
    except urllib.error.HTTPError as x:
        if x.code == 400 and depth < 4:  # too many nodes: split in four
            ms, mw = (s + n) / 2, (w + e) / 2
            return [g for q in ((s, w, ms, mw), (s, mw, ms, e), (ms, w, n, mw), (ms, mw, n, e)) for g in fetch(*q, depth + 1)]
        raise
    open(f, 'wb').write(b); print('osm tile', f.rsplit('/', 1)[1], len(b), 'bytes', flush=True); time.sleep(1)
    return [f]
files = []
for i in range(math.ceil((n - s) / STEP)):
    for j in range(math.ceil((e - w) / STEP)):
        files += fetch(s + i * STEP, w + j * STEP, min(n, s + (i + 1) * STEP), min(e, w + (j + 1) * STEP))
# merge without contributor names, ids or changesets, dropping objects repeated across tiles (each tile repeats the ways and nodes it shares with its neighbours)
seen = {'n': set(), 'w': set(), 'r': set()}; objs = {'n': [], 'w': [], 'r': []}
for f in files:
    for o in osmium.FileProcessor(f):
        k = 'n' if o.is_node() else 'w' if o.is_way() else 'r'
        if o.id in seen[k]: continue
        seen[k].add(o.id); base = dict(id=o.id, version=o.version, visible=True, tags={t.k: t.v for t in o.tags})
        if k == 'n': objs[k].append(osmium.osm.mutable.Node(location=(o.location.lon, o.location.lat), **base))
        elif k == 'w': objs[k].append(osmium.osm.mutable.Way(nodes=[r.ref for r in o.nodes], **base))
        else: objs[k].append(osmium.osm.mutable.Relation(members=[(m.type, m.ref, m.role) for m in o.members], **base))
if os.path.exists(out): os.remove(out)
wr = osmium.SimpleWriter(out)
for k, add in (('n', wr.add_node), ('w', wr.add_way), ('r', wr.add_relation)):
    for o in sorted(objs[k], key=lambda o: o.id): add(o)
wr.close()
print('osm merged', {k: len(v) for k, v in objs.items()}, os.path.getsize(out), 'bytes ->', out, flush=True)
# the API tiles carry contributor names and ids; keep none of that once merged
import shutil; shutil.rmtree(tmp)
