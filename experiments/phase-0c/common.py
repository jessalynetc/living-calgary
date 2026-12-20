"""Shared helpers for Phase 0C experiments. Bbox is always a parameter (S W N E, WGS84)."""
import argparse, hashlib, json, os, subprocess, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, '_work')          # gitignored: raw + intermediate data
DEFAULT_BBOX = (51.0280, -114.1000, 51.0610, -114.0340)  # DECISION LC-016: Downtown + Beltline
def bbox_args(desc):
    p = argparse.ArgumentParser(description=desc)
    p.add_argument('--bbox', nargs=4, type=float, metavar=('S', 'W', 'N', 'E'), default=DEFAULT_BBOX)
    p.add_argument('--work', default=WORK)
    return p
def signed(url):
    """Portal attachment URLs redirect to a short-lived (300 s) signed S3 URL; resolve fresh each time."""
    r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{redirect_url}', url], capture_output=True, text=True, timeout=60)
    return r.stdout.strip() or url
def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def manifest_add(entry):
    p = os.path.join(HERE, 'manifest.json')
    m = json.load(open(p)) if os.path.exists(p) else {'entries': []}
    m['entries'] = [e for e in m['entries'] if e.get('id') != entry['id']] + [entry]
    json.dump(m, open(p, 'w'), indent=2); open(p, 'a').write('\n')
def now(): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
