"""CTrain timetable for the scheduled-train feed (Phase 2A T3): from Calgary Transit's static GTFS, keep only the
light-rail routes (route_type 0), their trips, stop times, service calendar with holiday exceptions, and shapes.
Writes one small gzip JSON the server reads at start. Not live data: positions are worked out from the timetable.
usage: ctrain_schedule.py GTFS.zip OUT.json.gz"""
import sys, csv, io, gzip, json, zipfile, collections
z = zipfile.ZipFile(sys.argv[1]); out = sys.argv[2]
rd = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig'))
routes = {r['route_id']: {'short': r['route_short_name'], 'name': r['route_long_name'], 'color': r.get('route_color') or ''} for r in rd('routes.txt') if r['route_type'] == '0'}
trips = {t['trip_id']: t for t in rd('trips.txt') if t['route_id'] in routes}
st = collections.defaultdict(list)
def sec(s): h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + int(x)
for r in rd('stop_times.txt'):
    if r['trip_id'] in trips: st[r['trip_id']].append((int(r['stop_sequence']), sec(r['arrival_time']), sec(r['departure_time']), round(float(r['shape_dist_traveled'] or 0), 1)))
shapes = collections.defaultdict(list); want = {t['shape_id'] for t in trips.values()}
for r in rd('shapes.txt'):
    if r['shape_id'] in want: shapes[r['shape_id']].append((int(r['shape_pt_sequence']), round(float(r['shape_pt_lat']), 6), round(float(r['shape_pt_lon']), 6), round(float(r['shape_dist_traveled'] or 0), 1)))
svc = {t['service_id'] for t in trips.values()}
cal = {r['service_id']: {'days': [int(r[d]) for d in ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')], 'start': r['start_date'], 'end': r['end_date']} for r in rd('calendar.txt') if r['service_id'] in svc}
exc = [[r['service_id'], r['date'], int(r['exception_type'])] for r in rd('calendar_dates.txt') if r['service_id'] in svc]
T = []
for tid, t in trips.items():
    s = sorted(st[tid])
    if len(s) < 2: continue
    T.append({'id': tid, 'route': t['route_id'], 'head': t['trip_headsign'], 'svc': t['service_id'], 'shape': t['shape_id'], 'dir': t['direction_id'], 'st': [[a, d, x] for _, a, d, x in s]})
data = {'source': 'Calgary Transit static GTFS (City of Calgary, OGL)', 'routes': routes, 'calendar': cal, 'exceptions': exc,
        'shapes': {k: [[la, lo, x] for _, la, lo, x in sorted(v)] for k, v in shapes.items()}, 'trips': T}
with gzip.open(out, 'wt') as f: json.dump(data, f, separators=(',', ':'))
print('ctrain schedule', len(routes), 'routes', len(T), 'trips', len(data['shapes']), 'shapes', len(cal), 'services', len(exc), 'exceptions ->', out, flush=True)
