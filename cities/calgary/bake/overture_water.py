"""Static water shapes (rivers, lagoons, ponds) for the baked area from the newest Overture Maps release, written as
$G/overture/water.parquet in the columns tools/bake/bake.py reads. Water only: tools/bake/fetch_overture.py would
also overwrite building.parquet, which for Calgary holds the City's 3D buildings (ENG-08). Shapes only, no surface
motion or level (LC-020). Reads the public bucket anonymously.  usage: overture_water.py OUT_DIR"""
import os, sys, re, urllib.request, duckdb
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/bake'))
from geo import S, W, N, E
out = sys.argv[1]
x = urllib.request.urlopen('https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/', timeout=60).read().decode()
rel = sorted(re.findall(r'<Prefix>release/([0-9][^/]+)/</Prefix>', x))[-1]
c = duckdb.connect()
# DuckDB's default extension URL is plain http; fetch over https
c.execute("set custom_extension_repository='https://extensions.duckdb.org'")
c.execute("install spatial;load spatial;install httpfs;load httpfs")
c.execute("create secret anon (type s3, provider config, key_id '', secret '', region 'us-west-2')")
bb = f'bbox.xmin<{E + 0.01} and bbox.xmax>{W - 0.01} and bbox.ymin<{N + 0.01} and bbox.ymax>{S - 0.01}'
c.execute(f"copy (select id,subtype,class,names.primary as name,is_salt,ST_AsWKB(geometry) wkb from read_parquet('s3://overturemaps-us-west-2/release/{rel}/theme=base/type=water/*') where {bb} and ST_GeometryType(geometry) in ('POLYGON','MULTIPOLYGON')) to '{out}/water.parquet' (format parquet)")
print('overture', rel, 'water', c.execute(f"select subtype, class, count(*) from '{out}/water.parquet' group by all order by 3 desc").fetchall(), flush=True)
