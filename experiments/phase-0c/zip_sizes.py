"""Report compressed/uncompressed sizes of zip members over HTTP range reads (reads only the central directory)."""
import sys, os, io, zipfile, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import signed
class RangeFile(io.RawIOBase):
    def __init__(s, url):
        s.u = url; s.p = 0
        h = subprocess.run(['curl', '-s', '-r', '0-0', '-D', '-', '-o', '/dev/null', url], capture_output=True, text=True).stdout
        s.n = int([l for l in h.splitlines() if l.lower().startswith('content-range')][0].split('/')[-1])
    def seekable(s): return True
    def readable(s): return True
    def seek(s, o, w=0): s.p = o if w == 0 else (s.p + o if w == 1 else s.n + o); return s.p
    def tell(s): return s.p
    def read(s, k=-1):
        if k < 0: k = s.n - s.p
        if k == 0 or s.p >= s.n: return b''
        b = subprocess.run(['curl', '-s', '-r', f'{s.p}-{min(s.n, s.p + k) - 1}', s.u], capture_output=True).stdout
        s.p += len(b); return b
z = zipfile.ZipFile(RangeFile(signed(sys.argv[1])))
want = set(a for a in sys.argv[2:])
c = u = 0
for i in z.infolist():
    if not want or os.path.basename(i.filename) in want: c += i.compress_size; u += i.file_size
print({'members': len(want) or len(z.infolist()), 'compressed_bytes': c, 'uncompressed_bytes': u})
