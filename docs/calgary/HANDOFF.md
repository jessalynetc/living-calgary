# Handoff — Phase 2A (Calgary character)

## State
Branch `phase-2a/calgary-character` from `main` (`f8989be`), draft PR → `main`. Decisions LC-033 … LC-040 in [DECISIONS](DECISIONS.md); details in [10](10-PHASE-2A-CALGARY-CHARACTER.md).

## Reproduce
`CITY=calgary CALGARY_VENV=$PWD/.geo/venv-0c sh tools/bake.sh` (≈1 min with cached inputs). The recipe now also downloads Plus 15, pathways and bridges for the bake box (derived from the bbox, never hard-coded) into `.geo/calgary/p2a/`, runs `calgary_layers.py` (keeps the original buildings as `building_city.parquet`; reruns are idempotent), and writes the CTrain timetable to `data/calgary-ctrain.json.gz` (gitignored; the `ctrain-scheduled` feed and its tests skip if it is missing).

Server in this cloud container:
`CITY=calgary npm run build && CITY=calgary PORT=8787 CALGARY_AIRCRAFT_PERSONAL=1 NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NO_PROXY="$NO_PROXY,data.calgary.ca,api.weather.gc.ca" no_proxy="$no_proxy,data.calgary.ca,api.weather.gc.ca" npm start`. Without the NO_PROXY entries the bus feed times out through the proxy. Aircraft stay personal-use only (LC-029/030).

Before Boston/Seattle tests, move `web/public/city` aside and back afterwards.

## Known issues
- The server caches the built web app at start: restart it after every `npm run build`.
- Boston/Seattle unaffected by engine changes E2–E5 is judged **from the code paths only**; not verified by re-baking them (no raw data here). See [ENGINE-CHANGE-LEDGER](ENGINE-CHANGE-LEDGER.md) for how to verify.
- CTrain legend wording pending (LC-047).

## Next (only after owner approval)
Owner choice LC-047; P1: Plus 15 night glow; City OGL reply (LC-027); 2B prerequisites in doc 10.

- Phase 2A final round: Calgary Tower TIN restored (LC-051, 4 structures only); opening view SW2 from St. Patrick's Island looking SW (LC-048). Boston/Seattle not re-baked; judged from tests only.
- Phase 2A: opening view K2 (sky behind the skyline); haze diagnosis; E7 per-city atmosphere (LC-052). Sky gradient colours left as an open question.
- Phase 2A closed: E8 sky colours per city (LC-053); K2 opening view is the default. PR #7 ready for review. Visual polish → P1 on a real GPU; all 2A screenshots are SwiftShader `mini` tier.
