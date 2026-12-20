"""Calgary's own layers, added before tools/bake/bake.py runs (Phase 2A; no engine change).

1. Plus 15 (City "Plus 15 Bridges", fu7z-c7ar): the City 3D Buildings also model the skywalks as structures, and the
   engine extrudes every footprint from the ground, so each skywalk became a solid block across its street. Footprints
   that match a Plus 15 polygon (IoU > 0.5) are taken out of building.parquet (the original is kept as
   building_city.parquet). They go back in as raised walkways (min_height = posted clearance), drawn raised via bake.json "min_height".
2. River pathways (City "Parks Pathways", qndb-27qm) are added to the OSM road layer as cycleway-width paths.
   OpenStreetMap keeps priority: a City segment is dropped where 70 % or more of it lies within 6 m of an OSM
   footway, cycleway or path. City segments over a City bridge polygon (Bridges, vchq-db2i) are marked as bridges.
3. Named pedestrian bridges (a City bridge that carries a footway or pathway, OSM or City, and no OSM motor road) get a map label.
usage (CITY=calgary): calgary_layers.py G_DIR P2A_DIR  -> rewrites G/osm/layers.pkl and G/overture/building.parquet,
writes P2A_DIR/calgary_layers.json with the counts."""
import json, os, sys, pickle, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/bake'))
from geo import *
import numpy as np, shapely, duckdb
G, P = sys.argv[1], sys.argv[2]
frame = shapely.box(X0 - 1500, N0 - 1500, X1 + 1500, N1 + 1500)
rep = {}
# ---- 1. Plus 15 blocks out of the building input
bp, orig = f'{G}/overture/building.parquet', f'{G}/overture/building_city.parquet'
if not os.path.exists(orig): shutil.copy(bp, orig)
p15 = [to_local(shapely.geometry.shape(f['geometry'])) for f in json.load(open(f'{P}/fu7z-c7ar.geojson'))['features']]
con = duckdb.connect(); rows = con.execute(f"select id, wkb from '{orig}'").fetchall()
B = shapely.transform(shapely.from_wkb([bytes(r[1]) for r in rows]), lambda c: np.column_stack(fwd(c[:, 0], c[:, 1])))
T = shapely.STRtree(B); drop = set()
for g in p15:
    for j in T.query(g, predicate='intersects'):
        if B[j].intersection(g).area / B[j].union(g).area > 0.5: drop.add(rows[j][0])
con.execute("create temp table d(id varchar)"); con.executemany("insert into d values (?)", [[i] for i in drop])
# each walkway goes back in raised: base at its posted clearance (ESTIMATE 4.6 m where missing), 3.5 m deep
# (ESTIMATE). bake.json "min_height": true makes the bake draw it from that base.
def clr(p):
    try: return float(str(p.get('posted_clearance') or '').split()[0])
    except ValueError: return None
con.execute("create temp table w(id varchar, height double, min_height double, name varchar, class varchar, wkb blob)")
feats = json.load(open(f'{P}/fu7z-c7ar.geojson'))['features']; est = 0
for i, f in enumerate(feats):
    c = clr(f['properties']); est += c is None; c = c or 4.6
    con.execute("insert into w values (?,?,?,?,?,?)", [f'calgary-plus15:{i}', c + 3.5, c, 'Plus 15 skywalk network — City of Calgary', 'plus15', shapely.geometry.shape(f['geometry']).wkb])
# TIN structures the converter dropped (Calgary Tower and 3 small ones), as raised parts from tin_landmarks.py (LC-051)
tin = json.load(open(f'{P}/tin.json'))['rows'] if os.path.exists(f'{P}/tin.json') else []
for r in tin: con.execute("insert into w values (?,?,?,?,?,?)", [r['id'], r['height'], r['min_height'], None, None, bytes.fromhex(r['wkb'])])
con.execute(f"copy (select * from '{orig}' where id not in (select id from d) union all by name select * from w) to '{bp}' (format parquet)")
rep['plus15'] = {'polygons': len(p15), 'skywalk_blocks_removed_from_buildings': len(drop), 'walkways_added_raised': len(feats), 'clearance_estimated': est, 'deck_depth_m_estimate': 3.5}
rep['tin_structures'] = {'parts_added': len(tin), 'structures': sorted({r['id'].split(':')[1] for r in tin})}
# ---- 2. City pathways into the road layer
L = pickle.load(open(f'{G}/osm/layers.pkl', 'rb'))
L.setdefault('_osm_roads', list(L['road'])); L['road'] = list(L['_osm_roads']); L['poi'] = [p for p in L['poi'] if not str(p[7]).startswith('calgary-bridge:')]
osm_paths = [r[0] for r in L['road'] if r[1] == 8]; OT = shapely.STRtree(osm_paths)
motor = shapely.STRtree([r[0] for r in L['road'] if r[1] <= 6])
br = []
for b in json.load(open(f'{P}/vchq-db2i.json')):
    w = b.get('multipolygon')
    if not w: continue
    g = to_local(shapely.from_wkt(w))
    if g.intersects(frame): br.append((b.get('bridge_name') or '', b.get('location') or '', g))
BT = shapely.STRtree([g for _, _, g in br])
paths = [(f['properties'], to_local(shapely.geometry.shape(f['geometry']))) for f in json.load(open(f'{P}/qndb-27qm.geojson'))['features']]
added = dup = on_br = 0; lk = 0.0; carried = set()
for pr, g in paths:
    if (pr.get('life_cycle_status') or 'ACTIVE') != 'ACTIVE' or (pr.get('operational') or 'OPEN') != 'OPEN': continue
    for part in shapely.get_parts(shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g):
        if part.length < 3: continue
        near = OT.query(part.buffer(6), predicate='intersects')
        if near.size and part.intersection(shapely.union_all([osm_paths[i] for i in near]).buffer(6)).length >= 0.7 * part.length: dup += 1; continue
        hits = [i for i in BT.query(part, predicate='intersects') if part.intersection(br[i][2]).length > 0.5 * min(part.length, 30)]
        isbr = bool(hits); on_br += isbr; carried.update(hits)
        L['road'].append((part, 8, False, isbr, False, '0', 'Pathway (City of Calgary)', '', '', '', '', '', 'cycleway', '', ''))
        added += 1; lk += part.length
rep['pathways'] = {'city_segments': len(paths), 'added': added, 'dropped_as_osm_duplicate': dup, 'added_km': round(lk / 1000, 1), 'added_on_city_bridges': on_br, 'priority': 'OSM first; City fills gaps'}
# ---- 3. pedestrian bridge labels
labels = []
allp = [r[0] for r in L['road'] if r[1] == 8]; AP = shapely.STRtree(allp)
carried = {i for i, (_, _, g) in enumerate(br) if any(allp[j].intersection(g).length > 10 for j in AP.query(g, predicate='intersects'))}
for i in carried:
    nm, loc, g = br[i]
    if not nm or nm == 'None' or 'ramp' in nm.lower() or nm.split()[-1] in tuple('ABCDEFGHIJ'): continue  # access ramps and park structures are not bridges people name
    if any(motor.geometries[j].intersection(g).length > 10 for j in motor.query(g, predicate='intersects')): continue
    c = g.centroid; labels.append(nm)
    L['poi'].append((float(c.x), float(c.y), 'man_made', 'bridge', nm if 'bridge' in nm.lower() else nm + ' Bridge', '', 0.0, f'calgary-bridge:{i}'))
rep['pedestrian_bridges_labelled'] = sorted(labels); rep['city_bridges_in_frame'] = len(br)
pickle.dump(L, open(f'{G}/osm/layers.pkl', 'wb'))
json.dump(rep, open(f'{P}/calgary_layers.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
