#!/bin/sh
# Calgary's own recipe (run by tools/bake.sh, which sets CITY, ROOT, G and OUT). Downtown + Beltline only (LC-016).
#   ENG-08: buildings are the City of Calgary 3D Buildings (Multipatch), converted to the bake's building parquet.
#   ENG-09: ground is the City of Calgary 2 m LiDAR DEM, with Terrarium tiles only where the DEM does not reach.
#   Streets, parks, CTrain track and stations come from OpenStreetMap through its API (small bbox; see bake/osm_api.py).
# Needs Python 3.12 with the GDAL bindings (python3-gdal), so the venv uses the system site packages.
# Raw downloads and tiles stay under .geo/ and web/public/city: none of it goes into Git (LC-019).
set -e
: "${ROOT:?run this with: CITY=calgary npm run bake}"; cd "$ROOT"; B=tools/bake; C=cities/$CITY; X=experiments/phase-0c
mkdir -p "$G/osm" "$G/overture" "$G/ras" "$G/misc" "$G/bld" "$G/dem" "$OUT" "$ROOT/data"
V=${CALGARY_VENV:-$ROOT/.geo/venv-calgary}
[ -x "$V/bin/python" ] || { /usr/bin/python3.12 -m venv --system-site-packages "$V"; "$V/bin/pip" install -q "numpy<2" "scipy<1.14" -r $B/requirements.txt pyproj; }
PY=$V/bin/python
get() { [ -s "$2" ] || { echo "downloading $1"; curl -fSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
get "https://data.calgary.ca/download/npk7-z3bj/application%2Fx-zip-compressed" "$G/misc/gtfs_0.zip" || echo "no static GTFS; transit lines will be missing"
[ -s "$G/osm/region.osm.pbf" ] || "$PY" $C/bake/osm_api.py "$G/osm/region.osm.pbf"
# static water shapes only (Bow, Elbow, lagoons): no water surface motion or level (LC-020)
[ -s "$G/overture/water.parquet" ] || "$PY" $C/bake/overture_water.py "$G/overture"
[ -s "$G/osm/layers.pkl" ] || "$PY" $B/osm_extract.py "$G/osm/region.osm.pbf" "$G/osm/layers.pkl"
# ENG-08: the bake reads $G/overture/building.parquet; the City's buildings take the place of Overture's
BB=$("$PY" $C/bake/dem_dtm.py --bbox)
if [ ! -s "$G/overture/building.parquet" ]; then
  [ -s "$G/bld/bld/Buildings_3D.gdb.zip" ] || "$PY" $X/e1_fetch.py --work "$G/bld"
  "$PY" $X/e1_buildings.py --bbox $BB --work "$G/bld"
  cp "$G/bld/e1/building.parquet" "$G/overture/building.parquet"
fi
# ENG-09: City DEM on the 10 m grid, then fill_dtm fills what it does not cover
if [ ! -s "$G/ras/dtm10f.npy" ]; then
  [ -s "$G/dem/dem_bbox_3776.tif" ] || "$PY" $X/e2_fetch_dem.py --bbox $BB --work "$G/dem"
  "$PY" $C/bake/dem_dtm.py "$G/dem/dem_bbox_3776.tif" "$G/ras"
  "$PY" $B/fill_dtm.py "$G/ras"
fi
# Phase 2A: Plus 15 blocks out of the buildings, City river pathways and pedestrian bridge labels in (see the script)
# extent comes from city.json bounds via the grid bbox (S W N E), padded like osm_extract: no coordinates here
mkdir -p "$G/p2a"; set -- $BB; BOX="$(awk -v s=$1 -v w=$2 -v n=$3 -v e=$4 'BEGIN{printf "%.4f,%.4f,%.4f,%.4f", n+0.015, w-0.015, s-0.015, e+0.015}')"
Q='$limit=50000&$where=within_box'
get "https://data.calgary.ca/resource/fu7z-c7ar.geojson?${Q}(polygon,$BOX)" "$G/p2a/fu7z-c7ar.geojson"
get "https://data.calgary.ca/resource/qndb-27qm.geojson?${Q}(the_geom,$BOX)" "$G/p2a/qndb-27qm.geojson"
get "https://data.calgary.ca/resource/vchq-db2i.json?\$limit=5000" "$G/p2a/vchq-db2i.json"
# LC-051: structures stored as TIN meshes (Calgary Tower) cut into raised parts; only those, nothing else
"$PY" $C/bake/tin_landmarks.py "$G/bld/bld/Buildings_3D.gdb.zip" $BB "$G/p2a/tin.json"
"$PY" $C/bake/calgary_layers.py "$G" "$G/p2a"
# Phase 2A T3: CTrain timetable for the scheduled-train feed (not live)
"$PY" $C/bake/ctrain_schedule.py "$G/misc/gtfs_0.zip" "$ROOT/data/calgary-ctrain.json.gz"
"$PY" $B/bake.py "$G" "$OUT"
"$PY" $B/shore.py "$G" "$OUT"
"$PY" $B/shapes.py "$G" "$OUT"
"$PY" $B/codec.py "$OUT"
echo "$CITY baked into $OUT"
