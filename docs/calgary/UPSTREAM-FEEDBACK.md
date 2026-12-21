# Upstream feedback for Living Boston (draft, not sent)

> Internal note: this file stays in the Living Calgary repository. Nothing here has been posted upstream, and no one has been contacted. The owner decides whether, when and how to send any of it. Each section below is written so it can be pasted as one GitHub issue. Commit IDs refer to the Living Calgary fork.

---

## Opening note (for the first issue or a discussion post)

Hi! We've been building **Living Calgary**, a fork of Living Boston that adds Calgary as a new city pack under `cities/calgary/`. It covers Downtown and the Beltline: City of Calgary 3D buildings and terrain, Calgary Transit buses, CTrains placed from the published timetable, and the Plus 15 skywalks. Thank you for making the project so easy to extend. The city-pack design meant almost everything stayed inside our own folder.

While doing it we hit a few things in the shared engine that other cities will probably run into too. Below are the ones we think are worth raising, each with how we worked around it. We're happy to open PRs for any you'd like, or to leave them as notes. No pressure either way.

---

## 1. Per-city About text (E1)

**Problem:** About's opening paragraph is the city description plus a fixed engine sentence ("The trains, buses, ferries and planes are real…"). That isn't true for every city: Calgary has no ferries, and its trains are scheduled rather than live. A city also can't add a sentence or credit that only shows while a particular feed is running.

**Reproduce:** Add a city without ferries or live trains and open About.

**What Calgary did:** Added three optional keys to `text` in `city.json`:
- `about` replaces the paragraph;
- `aboutIf` adds a sentence while a feed id is running;
- `creditsIf` adds a credit while a feed id is running.

**Suggested general fix:** The same: optional keys, with the current text kept when they're absent.

**Risk:** Low. The keys are default-off, and a test checks that Boston and Seattle text is byte-identical.

**Commit available:** Yes, `aa98ae0` (`shared/city.ts`, `web/src/ui/app.ts`, `tests/about.test.ts`).

---

## 2. Bake ignores `min_height` (E2)

**Problem:** `tools/bake/bake.py` extrudes every footprint from the ground and never reads `min_height`. Anything raised gets drawn as a solid block from the ground up: skywalks, overhangs, building parts on podiums. In Calgary, 64 Plus 15 skywalks became walls blocking the streets they cross.

**Reproduce:** Bake a building row with `min_height` = 5 and `height` = 9. It comes out as a 9 m block from the ground.

**What Calgary did:** `bake.json` `"min_height": true` makes the bake extrude from `ground + min_height` to `ground + height`. Pitched roofs are skipped for raised parts.

**Suggested general fix:** The same opt-in flag, or make it the default once you've checked that Overture's `min_height` values in Boston don't produce floating parts you don't want.

**Risk:** Low while opt-in. As a default it changes any city whose Overture data carries `min_height`.

**Commit available:** Yes, part of `68073e1` (`tools/bake/bake.py`: `MIN_H`, `lift`).

---

## 3. 120 m building height cap (E3)

**Problem:** `bake.py` clips every building height to 120 m (`np.clip(h, 2.6, 120)`). Calgary has 36 taller structures (up to 243 m), and other cities will too. The tile format can store up to 255 m above the base.

**Reproduce:** Bake any city with a tower over 120 m; it is drawn at 120 m.

**What Calgary did:** `bake.json` `"max_height"` (capped at 255); Calgary uses 255.

**Suggested general fix:** Raise the default to 255, or keep 120 and make it configurable as above.

**Risk:** Very low. Changing the default would make existing tall buildings taller, which might change how a skyline looks.

**Commit available:** Yes, part of `68073e1` (`tools/bake/bake.py`: `MAX_H`).

---

## 4. Edge-of-world fog assumes a large bake (E4)

**Problem:** The edge fog in `web/src/engine/env.ts` `fog()` uses fixed margins: 0.7–1.7 km, a 3 km fade, ±1.3 km noise, and an open east side. That suits a 30–50 km bake. A small bake (Calgary's core is ~5 × 4 km) ends up almost entirely inside the margin, so the whole scene looks hazy whatever the weather or time.

**Reproduce:** Bake a ~5 km area and look at it at noon in clear weather: heavy haze everywhere.

**What Calgary did:** A scale factor `s = min(width, height) / 20 km`. Frames of 20 km or more run the original code unchanged. Smaller frames close all four edges, are fully fogged at the edge, and fade over `4 km × s`, with the noise kept from opening the edge.

**Suggested general fix:** The same, or expose the margins in `city.json`.

**Risk:** Low. Frames of 20 km and more take the original branch (Boston ~49 km and Seattle ~34 km judging by their bounds; not re-baked to confirm).

**Commit available:** Yes, part of `68073e1` (`web/src/engine/env.ts`).

---

## 5. High-altitude cities lose nearby ground and show the sea plane (E5)

**Problem:** Several things in `web/src/engine/tiles.ts` assume the ground is near sea level:
- the tile distance used for level of detail;
- the visibility sphere at `y = 60`;
- the mesh, tree and lamp bounding spheres around `y = 20–40`.

At Calgary's ~1,040 m, tiles right under or in front of the camera are judged far away or off-screen and are not drawn. The 260 km sea plane at `y = 0` then shows through, so buildings appear to stand in water. Heavy edge fog had been hiding this.

**Reproduce:** Bake any city whose ground is ~1 km above sea level (Denver, Calgary, Johannesburg…). Orbit with the camera fairly low and look down in front of it: patches of sea appear where the nearby ground should be.

**What Calgary did:** Measure tile distance and culling from the ground height under the tile (`highGround`) and centre mesh bounding spheres on the tile's real heights. This applies only where the ground is more than 500 m above sea level, so sea-level cities choose tiles exactly as before.

**Suggested general fix:** Always measure from ground height; the 500 m threshold only exists to make our change provably neutral for Boston and Seattle. Separately, a high-altitude city doesn't need the sea plane at all (see 7).

**Risk:** Low. It changes which tiles load for high-altitude cities only.

**Commit available:** Yes, part of `68073e1` (`web/src/engine/tiles.ts`). We think this is the most useful one for other cities.

---

## 6. Legend wording is fixed (E6)

**Problem:** The legend in `web/src/ui/app.ts` hard-codes each data basis ("Scheduled — published, not confirmed"). Calgary needed "Scheduled, not live" for CTrains placed from the timetable, so the legend matches the hover text and About.

**Reproduce:** Try to change the wording of any legend row for one city.

**What Calgary did:** Optional `text.legend` in `city.json`, mapping a basis to a new explanation or a `[label, explanation]` pair. Rows without an entry keep the engine wording. A test checks that Boston and Seattle get the unchanged legend.

**Suggested general fix:** The same.

**Risk:** Very low (default-off).

**Commit available:** Yes, `5836614` (`shared/city.ts`, `web/src/ui/app.ts`, `tests/about.test.ts`).

---

## 7. A sea plane at 0 m for inland, high-altitude cities

**Problem:** `tiles.ts` always adds a 260 km sea plane at `y = uTide` (≈ 0 m). For an inland city 1 km up, it sits far below the ground. Any gap shows it: the edge of the bake, a missing tile, a culling bug like 5.

**Reproduce:** As in 5, or look past the edge of a high-altitude bake with light fog.

**What Calgary did:** Nothing directly. Fixes 4 and 5 keep it out of view.

**Suggested general fix:** Skip the sea plane when the city has no ocean water (the bake already knows this: Overture "ocean" count is 0), or place it at the lowest ground height.

**Risk:** Low.

**Commit available:** No.

---

## 8. Boston's tile tests read whichever city is baked

**Problem:** `cities/boston/tests/boston.test.ts` runs its "baked city" checks whenever `web/public/city/meta.json` exists, without checking which city it is. `tests/city.test.ts` does check, via `tilesCity() !== CITY.id`. With another city baked into `web/public/city`, Boston's tests fail.

**Reproduce:** Bake Seattle (or any city), then run `CITY=boston npx vitest run`.

**What Calgary did:** We move `web/public/city` aside before running Boston tests and put it back afterwards (documented in our HANDOFF).

**Suggested general fix:** Use the same city-id check as `tests/city.test.ts` in `boston.test.ts`.

**Risk:** None.

**Commit available:** No (one-line change; happy to make one).

---

## 9. The server caches the built web app in memory

**Problem:** In production mode (`npm start`) the server serves the web build it found at startup. After `npm run build` the old version keeps being served until the server restarts. We lost time testing fixes that weren't actually running.

**Reproduce:** Start the server, change the web code, run `npm run build`, reload the page: the old code still runs.

**What Calgary did:** We restart the server after each build (noted in HANDOFF).

**Suggested general fix:** A one-line note in the README or `npm start` output. Or re-read `dist/` when its index changes, or serve without caching when `NODE_ENV` isn't production.

**Risk:** None for a doc note.

**Commit available:** No.

---

## 10. `fetch_overture.py` overwrites the building file

**Problem:** `tools/bake/fetch_overture.py` writes water and `building.parquet` together. A city that supplies its own buildings (Calgary uses the City's 3D buildings) can't get Overture water without losing its buildings.

**Reproduce:** Put a custom `building.parquet` in `$G/overture/` and run `fetch_overture.py`.

**What Calgary did:** A city-local `cities/calgary/bake/overture_water.py` that fetches water only.

**Suggested general fix:** A flag (`--only water`) or separate output names, or skip `building.parquet` when one already exists.

**Risk:** Low.

**Commit available:** Our city-local script could be adapted.

---

## 11. Node `fetch` ignores the HTTPS proxy

**Problem:** Behind a corporate or sandbox proxy, Node's built-in `fetch` (undici) doesn't use `HTTPS_PROXY` unless `NODE_USE_ENV_PROXY=1` is set (Node 22+). Feeds silently time out. Conversely, hosts that are reachable directly can time out *through* the proxy, so `NO_PROXY` matters too.

**Reproduce:** Run the server where outbound traffic must go through a proxy.

**What Calgary did:** We start the server with `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=… NO_PROXY=…` (in HANDOFF).

**Suggested general fix:** A short "running behind a proxy" note in the docs.

**Risk:** None.

**Commit available:** No.

---

## 12. DuckDB extensions download over HTTP by default

**Problem:** DuckDB fetches `spatial` and `httpfs` from `http://extensions.duckdb.org` by default. Networks that only allow HTTPS block it, and the bake fails at the first extension load.

**Reproduce:** Run a bake script on a network that blocks plain HTTP.

**What Calgary did:** `set custom_extension_repository='https://extensions.duckdb.org'` before installing extensions (`cities/calgary/bake/overture_water.py`).

**Suggested general fix:** The same line in the shared Overture script.

**Risk:** None.

**Commit available:** Yes, our script has the line.

---

## 13. No timetable playback for vehicles without live positions

**Problem:** Many cities publish GTFS schedules but no live positions for some modes (Calgary's CTrain). The engine supports `basis: 'scheduled'` entities but has no shared way to place them from a timetable. Calgary's full `stop_times.txt` is ~123 MB, too heavy to parse at startup.

**What Calgary did:**
- A bake step (`cities/calgary/bake/ctrain_schedule.py`) that keeps one route type and writes a compact JSON (~465 kB).
- A city adapter (`cities/calgary/adapters/transit/ctrain-scheduled.ts`) that applies `calendar` and `calendar_dates`, handles trips past midnight, and interpolates along `shape_dist_traveled`.
- Tests, including one where every network call fails.

**Suggested general fix:** Make this a shared "scheduled feed" adapter driven by `bake.json` (route types to keep).

**Risk:** Medium in effort, low in behaviour (opt-in).

**Commit available:** Yes, the Calgary adapter and bake script, which would need generalising.

---

## 14. Fog and atmosphere should be configurable per city

**Problem:** Fog density, fog colour and exposure are the same everywhere. A dry high-altitude city (Calgary, 1,050 m) looks as hazy as a coastal one, and with a small bake frame the fog colour fills the far band, so a neutral grey reads as a grey sky.

**What Calgary did:** E7. `atmosphere: {fog, fogTint, exposure}` in `city.json`, applied after `applySky` by a pure function `applyAtmosphere`; no key means the identical values. Test included.

**Suggested general fix:** Take E7 and E8 (per-city sky keyframe colours, `sky.keys`) together. Both are opt-in and tested.

**Risk:** Low (opt-in, tested).

**Commit available:** Yes, the E7 commit.

---

## Not raised (Calgary-specific)

City licensing, our data sources, aircraft terms, and the container's network setup are ours to handle and aren't included here.
