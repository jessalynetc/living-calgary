"""E3: CTrain presence in Calgary Transit GTFS-realtime Vehicle Positions, bounded sampling window.
Downloads static GTFS once (manifested), then polls the vehicle-positions feed every --interval seconds (>= 30 s,
the provider's stated update cadence) for --minutes. Feeds are parsed IN MEMORY and discarded; only per-poll
aggregates are written (no vehicle IDs, labels, plates or positions are stored).
Total transfer is capped by --max-mb (default 30, owner ceiling)."""
import csv, io, json, os, sys, time, zipfile, collections, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from google.transit import gtfs_realtime_pb2
p = bbox_args(__doc__)
p.add_argument('--minutes', type=float, default=15); p.add_argument('--interval', type=float, default=30); p.add_argument('--max-mb', type=float, default=30)
a = p.parse_args(); S, W, N, E = a.bbox
assert a.interval >= 30, 'respect the provider 30 s cadence'
VP = 'https://data.calgary.ca/download/am7c-qe3u/application%2Foctet-stream'
GT = 'https://data.calgary.ca/download/npk7-z3bj/application%2Fx-zip-compressed'
os.makedirs(a.work, exist_ok=True); budget = a.max_mb * 1e6; used = 0
gz = os.path.join(a.work, 'CT_GTFS.zip')
if not os.path.exists(gz):
    urllib.request.urlretrieve(GT, gz)
    manifest_add({'id': 'calgary-transit-gtfs-static', 'source_url': GT, 'retrieved_utc': now(), 'bytes': os.path.getsize(gz), 'sha256': sha256(gz), 'licence': 'OGL - City of Calgary v2.1'})
used += os.path.getsize(gz)
z = zipfile.ZipFile(gz)
rd = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')))
routes = {r['route_id']: r for r in rd('routes.txt')}
trips = {t['trip_id']: t['route_id'] for t in rd('trips.txt')}
names = z.namelist()
cal = rd('calendar.txt') if 'calendar.txt' in names else []
static = {'files': sorted(names), 'routes': len(routes), 'trips': len(trips),
          'route_types': dict(collections.Counter(r['route_type'] for r in routes.values())),
          'rail_routes': sorted(f"{r['route_id']}:{r.get('route_short_name','')}:{r.get('route_long_name','')}" for r in routes.values() if r['route_type'] in ('0', '1', '2')),
          'calendar_span': [min((c['start_date'] for c in cal), default=None), max((c['end_date'] for c in cal), default=None)],
          'feed_info': rd('feed_info.txt')[0] if 'feed_info.txt' in names else None, 'agency': [ag.get('agency_name') + ' / ' + ag.get('agency_timezone') for ag in rd('agency.txt')]}
polls = []; uniq_rail = set(); uniq_all = set(); end = time.time() + a.minutes * 60
while time.time() < end:
    t = time.time()
    try:
        raw = urllib.request.urlopen(VP, timeout=30).read(); used += len(raw)
    except Exception as e:
        polls.append({'utc': now(), 'error': repr(e)}); time.sleep(a.interval); continue
    fm = gtfs_realtime_pb2.FeedMessage(); fm.ParseFromString(raw); del raw
    c = collections.Counter(); ages = []
    for ent in fm.entity:
        if not ent.HasField('vehicle'): continue
        v = ent.vehicle; c['vehicles'] += 1
        tid = v.trip.trip_id if v.HasField('trip') else ''
        rid = trips.get(tid, '') or (v.trip.route_id if v.HasField('trip') else '')  # static join first
        if tid: c['with_trip_id'] += 1
        if tid and tid in trips: c['trip_join_ok'] += 1
        rt = routes.get(rid, {}).get('route_type')
        c[f'route_type_{rt}'] += 1
        if v.HasField('position'):
            la, lo = v.position.latitude, v.position.longitude
            inb = S <= la <= N and W <= lo <= E
            if inb: c['in_bbox'] += 1
            if inb and rt == '0': c['rail_in_bbox'] += 1
        if v.timestamp: ages.append(fm.header.timestamp - v.timestamp)
        key = hash((v.vehicle.id, 'salt-per-run'))  # in-memory only, for unique counts; never written
        uniq_all.add(key)
        if rt == '0': uniq_rail.add(key)
    ages.sort()
    polls.append({'utc': now(), 'header_age_s': round(t - fm.header.timestamp, 1), 'incrementality': fm.header.incrementality, 'gtfs_rt_version': fm.header.gtfs_realtime_version, **c,
                  'vehicle_ts_age_s_p50': ages[len(ages) // 2] if ages else None, 'vehicle_ts_age_s_max': ages[-1] if ages else None})
    print(json.dumps(polls[-1]), flush=True)
    if used > budget: polls.append({'utc': now(), 'stopped': 'download ceiling reached'}); break
    time.sleep(max(0, a.interval - (time.time() - t)))
ok = [q for q in polls if 'vehicles' in q]
agg = lambda k: [q.get(k, 0) for q in ok]
res = {'bbox': [S, W, N, E], 'window_utc': [polls[0]['utc'], polls[-1]['utc']] if polls else None, 'polls': len(polls), 'polls_ok': len(ok), 'bytes_total': used, 'static': static,
       'vehicles_per_poll': {'min': min(agg('vehicles')), 'max': max(agg('vehicles'))} if ok else None,
       'rail_route_type0_per_poll': {'min': min(agg('route_type_0')), 'max': max(agg('route_type_0'))} if ok else None,
       'rail_in_bbox_per_poll_max': max(agg('rail_in_bbox')) if ok else None,
       'in_bbox_per_poll': {'min': min(agg('in_bbox')), 'max': max(agg('in_bbox'))} if ok else None,
       'trip_join_rate': (sum(agg('trip_join_ok')) / max(1, sum(agg('with_trip_id')))) if ok else None,
       'with_trip_id_share': (sum(agg('with_trip_id')) / max(1, sum(agg('vehicles')))) if ok else None,
       'header_age_s': {'min': min(q['header_age_s'] for q in ok), 'max': max(q['header_age_s'] for q in ok)} if ok else None,
       'unique_vehicles_seen': len(uniq_all), 'unique_rail_vehicles_seen': len(uniq_rail), 'per_poll': polls}
json.dump(res, open(os.path.join(a.work, 'e3_result.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('per_poll',)}, indent=1))
