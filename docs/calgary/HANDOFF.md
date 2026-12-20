# Handoff — Phase 2A (Calgary character)

## State
Branch `phase-2a/calgary-character` from `main` (`f8989be`), draft PR → `main`. Decisions LC-033 … LC-040 in [DECISIONS](DECISIONS.md); details in [10](10-PHASE-2A-CALGARY-CHARACTER.md).

## Reproduce
`CITY=calgary CALGARY_VENV=$PWD/.geo/venv-0c sh tools/bake.sh` (≈1 min with cached inputs). The recipe now also downloads Plus 15, pathways and bridges for the bake box (derived from the bbox, never hard-coded) into `.geo/calgary/p2a/`, runs `calgary_layers.py` (keeps the original buildings as `building_city.parquet`; reruns are idempotent), and writes the CTrain timetable to `data/calgary-ctrain.json.gz` (gitignored; the `ctrain-scheduled` feed and its tests skip if it is missing).

Server in this cloud container:
`CITY=calgary npm run build && CITY=calgary PORT=8787 CALGARY_AIRCRAFT_PERSONAL=1 NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NO_PROXY="$NO_PROXY,data.calgary.ca,api.weather.gc.ca" no_proxy="$no_proxy,data.calgary.ca,api.weather.gc.ca" npm start`. Without the NO_PROXY entries the bus feed times out through the proxy. Aircraft stay personal-use only (LC-029/030).

Before Boston/Seattle tests, move `web/public/city` aside and back afterwards.

## Known issues
- Edge-of-world fog covers most of the small frame (LC-039); the river corridor is fully fogged.
- Towers capped at 120 m (LC-040). Plus 15 not drawn raised (LC-037).
- Container reports Calgary as UTC−6; MST is UTC−7 (OPEN QUESTION).

## Next (only after owner approval)
Engine changes (min_height, edge fog or wider bounds, height cap), then Plus 15 day/night options; City OGL reply (LC-027); 2B prerequisites in doc 10.
