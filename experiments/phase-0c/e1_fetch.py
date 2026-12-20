"""E1a: download the City's citywide Multipatch file geodatabase (single official artefact; ~369 MB) with a hard
size ceiling (owner DECISION: <= 400 MB), and record it in manifest.json. The bbox clip happens in e1_buildings.py."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
URL = "https://data.calgary.ca/api/views/cchr-krqg/files/33eaa584-0e5f-4c70-a093-b222d3077a2f?download=true&filename=Buildings_3D.gdb.zip"
CEIL = 400 * 1024 * 1024
a = bbox_args(__doc__).parse_args()
d = os.path.join(a.work, 'bld'); os.makedirs(d, exist_ok=True); out = os.path.join(d, 'Buildings_3D.gdb.zip')
if not os.path.exists(out):
    subprocess.run(['curl', '-sfL', '--max-filesize', str(CEIL), '-o', out + '.part', signed(URL)], check=True); os.rename(out + '.part', out)
assert os.path.getsize(out) <= CEIL
manifest_add({'id': 'calgary-3d-buildings-multipatch-gdb', 'source_url': URL, 'retrieved_utc': os.environ.get('RETRIEVED_UTC') or now(), 'bytes': os.path.getsize(out),
              'sha256': sha256(out), 'layer': 'Buildings3D_2023January3 (457,474 features; layer CRS declared Calgary_3TM_WGS_1984_W114)',
              'licence': 'OGL - City of Calgary v2.1 (portal); OPEN RISK LC-018: metadata PDF "All rights reserved"'})
print(out, os.path.getsize(out))
