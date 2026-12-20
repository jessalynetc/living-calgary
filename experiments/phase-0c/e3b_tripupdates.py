"""E3b: one-shot check whether CTrain (route_type 0) trips appear in GTFS-RT Trip Updates (predictions, NOT positions).
Parsed in memory; only counts are written. Requires E3's static GTFS in --work."""
import csv, io, json, os, sys, time, zipfile, collections, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from google.transit import gtfs_realtime_pb2
a = bbox_args(__doc__).parse_args()
TU = 'https://data.calgary.ca/download/gs4m-mdc2/application%2Foctet-stream'
z = zipfile.ZipFile(os.path.join(a.work, 'CT_GTFS.zip'))
rd = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), 'utf-8-sig')))
routes = {r['route_id']: r['route_type'] for r in rd('routes.txt')}; trips = {t['trip_id']: t['route_id'] for t in rd('trips.txt')}
raw = urllib.request.urlopen(TU, timeout=60).read(); n = len(raw)
fm = gtfs_realtime_pb2.FeedMessage(); fm.ParseFromString(raw); del raw
c = collections.Counter(); has_vehicle_pos = 0
for e in fm.entity:
    if not e.HasField('trip_update'): continue
    tu = e.trip_update; tid = tu.trip.trip_id; rt = routes.get(trips.get(tid, '') or tu.trip.route_id)
    c['trip_updates'] += 1; c[f'route_type_{rt}'] += 1; c['join_ok'] += tid in trips
res = {'utc': now(), 'bytes': n, 'header_age_s': round(time.time() - fm.header.timestamp, 1), **c}
json.dump(res, open(os.path.join(a.work, 'e3b_result.json'), 'w'), indent=1); print(json.dumps(res))
