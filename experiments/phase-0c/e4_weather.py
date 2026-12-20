"""E4: weather station suitability for --bbox (metadata + small sample only).
For each ECCC/MSC station candidate (0B) and any SWOB partner station near the bbox: distance from bbox centre,
observed update interval over the last --hours of swob-realtime, and field completeness of key variables."""
import json, math, os, sys, time, urllib.parse, urllib.request, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
p = bbox_args(__doc__); p.add_argument('--hours', type=float, default=6); p.add_argument('--radius-km', type=float, default=25)
a = p.parse_args(); S, W, N, E = a.bbox
c_lat, c_lon = (S + N) / 2, (W + E) / 2
API = 'https://api.weather.gc.ca/collections'
used = 0
def get(path, **q):
    global used
    u = f'{API}/{path}?' + urllib.parse.urlencode({'f': 'json', **q}); b = urllib.request.urlopen(u, timeout=60).read(); used += len(b); return json.loads(b)
def km(la, lo): return 6371.0088 * 2 * math.asin(math.sqrt(math.sin(math.radians(la - c_lat) / 2) ** 2 + math.cos(math.radians(la)) * math.cos(math.radians(c_lat)) * math.sin(math.radians(lo - c_lon) / 2) ** 2))
dlat = a.radius_km / 111; dlon = a.radius_km / (111 * math.cos(math.radians(c_lat)))
bb = f'{c_lon - dlon},{c_lat - dlat},{c_lon + dlon},{c_lat + dlat}'
stations = []
for coll in ('swob-stations', 'swob-partner-stations'):
    for f in get(coll + '/items', bbox=bb, limit=200)['features']:
        pr = f['properties']; lo, la = f['geometry']['coordinates'][:2]
        stations.append({'collection': coll, 'msc_id': pr.get('msc_id'), 'name': pr.get('name'), 'provider': pr.get('data_provider'), 'network': pr.get('dataset_network'),
                         'iata_id': pr.get('iata_id'), 'distance_km_from_bbox_centre': round(km(la, lo), 2), 'inside_bbox': S <= la <= N and W <= lo <= E,
                         'elev_m': pr.get('elev') or (f['geometry']['coordinates'][2] if len(f['geometry']['coordinates']) > 2 else None)})
end = time.gmtime(); start = time.gmtime(time.time() - a.hours * 3600); dt = time.strftime('%Y-%m-%dT%H:%M:%SZ', start) + '/' + time.strftime('%Y-%m-%dT%H:%M:%SZ', end)
# SWOB stores values under the bare element name; variants differ by station type, so accept any listed alias
KEYS = {'temperature': ['air_temp'], 'humidity': ['rel_hum', 'avg_rel_hum_pst1hr'], 'wind_speed': ['avg_wnd_spd_10m_pst10mts', 'avg_wnd_spd_10m_pst2mts', 'avg_wnd_spd_10m_pst1hr'],
        'wind_dir': ['avg_wnd_dir_10m_pst10mts', 'avg_wnd_dir_10m_pst2mts', 'avg_wnd_dir_10m_pst1hr'], 'pressure': ['stn_pres', 'mslp'],
        'precip_1h': ['pcpn_amt_pst1hr', 'rnfl_amt_pst1hr'], 'snow_depth': ['snw_dpth', 'avg_snw_dpth_pst5mts'], 'visibility': ['vis', 'avg_vis_pst10mts']}
for s in stations:
    if not s['msc_id']: continue
    try:
        fs = get('swob-realtime/items', **{'msc_id-value': s['msc_id'], 'datetime': dt, 'limit': 500, 'sortby': 'date_tm-value'})['features']
    except Exception as e:
        s['sample_error'] = repr(e); continue
    times = sorted({f['properties'].get('date_tm-value') for f in fs if f['properties'].get('date_tm-value')})
    tt = [time.mktime(time.strptime(t[:19], '%Y-%m-%dT%H:%M:%S')) for t in times]
    gaps = sorted(round((b - a_) / 60, 1) for a_, b in zip(tt, tt[1:]))
    comp = {}
    for k, aliases in KEYS.items():
        present = [f for f in fs if any(f['properties'].get(al) not in (None, '', 'MSNG') for al in aliases)]
        comp[k] = round(len(present) / len(fs), 3) if fs else None
    s.update({'sample_records': len(fs), 'sample_window_utc': dt, 'distinct_obs_times': len(times), 'interval_min_median': gaps[len(gaps) // 2] if gaps else None,
              'interval_min_max': gaps[-1] if gaps else None, 'latest_obs_utc': times[-1] if times else None, 'field_completeness': comp})
stations.sort(key=lambda s: s['distance_km_from_bbox_centre'])
res = {'bbox': [S, W, N, E], 'centre': [c_lat, c_lon], 'radius_km': a.radius_km, 'bytes_total': used, 'stations': stations,
       'open_meteo': 'not sampled: API host api.open-meteo.com is not on the environment allowlist (owner approval required to add)'}
json.dump(res, open(os.path.join(a.work, 'e4_result.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
