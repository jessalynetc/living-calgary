import { readFileSync, existsSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import { defineAdapter, localDate, localOffsetMs } from '../../../../server/src/core/adapter.ts';
import type { Entity } from '../../../../shared/model.ts';
import { ROOT } from '../../../../server/src/core/load.ts';

/**
 * CTrain positions worked out from Calgary Transit's published timetable (static GTFS), NOT live: Calgary Transit's
 * real-time vehicle feed carries buses only (Phase 0C E3). Every train is marked basis 'scheduled' and labelled
 * "Scheduled, not live". It reads a timetable baked to data/calgary-ctrain.json.gz (cities/calgary/bake/ctrain_schedule.py)
 * and fetches nothing, so it keeps running when the live feeds are down. Service days follow the GTFS calendar and its
 * holiday exceptions in the city's time zone; trips past midnight belong to the previous service day.
 */
export const FILE = join(ROOT, 'data', 'calgary-ctrain.json.gz');
export const LABEL = 'Scheduled, not live';
const COLOR: Record<string, string> = { '201': '#C8102E', '202': '#0067B1' };
type Pt = [lat: number, lon: number, dist: number];
interface Trip { id: string; route: string; head: string; svc: string; shape: string; dir: string; st: [arr: number, dep: number, dist: number][] }
export interface Schedule { routes: Record<string, { short: string; name: string }>; calendar: Record<string, { days: number[]; start: string; end: string }>; exceptions: [string, string, number][]; shapes: Record<string, Pt[]>; trips: Trip[] }

export const load = (f = FILE): Schedule | undefined => existsSync(f) ? JSON.parse(gunzipSync(readFileSync(f)).toString('utf8')) : undefined;

/** Services running on a local date (YYYYMMDD), calendar plus exceptions. */
export function services(s: Schedule, ymd: string): Set<string> {
  const d = new Date(Date.UTC(+ymd.slice(0, 4), +ymd.slice(4, 6) - 1, +ymd.slice(6, 8))), wd = (d.getUTCDay() + 6) % 7, on = new Set<string>();
  for (const [id, c] of Object.entries(s.calendar)) if (c.start <= ymd && ymd <= c.end && c.days[wd]) on.add(id);
  for (const [id, date, type] of s.exceptions) if (date === ymd) type === 1 ? on.add(id) : on.delete(id);
  return on;
}

function at(shape: Pt[], dist: number): { lat: number; lon: number; heading: number } {
  let i = 1; while (i < shape.length - 1 && shape[i][2] < dist) i++;
  const a = shape[i - 1], b = shape[i], f = b[2] > a[2] ? Math.min(1, Math.max(0, (dist - a[2]) / (b[2] - a[2]))) : 0;
  const lat = a[0] + (b[0] - a[0]) * f, lon = a[1] + (b[1] - a[1]) * f;
  const heading = (Math.atan2((b[1] - a[1]) * Math.cos((lat * Math.PI) / 180), b[0] - a[0]) * 180) / Math.PI;
  return { lat, lon, heading: (heading + 360) % 360 };
}

/** Every CTrain the timetable puts on the line at time t (epoch ms). */
export function positions(s: Schedule, t: number): Entity[] {
  const today = localDate(t), off = localOffsetMs(t), secs = Math.floor(((t + off) % 864e5) / 1000), out: Entity[] = [];
  const ymd = (iso: string) => iso.replaceAll('-', ''), yest = localDate(t - 864e5);
  for (const [day, sec] of [[ymd(today), secs], [ymd(yest), secs + 86400]] as const) {
    const on = services(s, day);
    for (const tr of s.trips) {
      if (!on.has(tr.svc)) continue;
      const st = tr.st; if (sec < st[0][1] || sec > st[st.length - 1][0]) continue;
      let dist = st[0][2];
      for (let i = 0; i < st.length; i++) {
        if (sec <= st[i][1]) { dist = sec >= st[i][0] ? st[i][2] : st[i - 1][2] + (st[i][2] - st[i - 1][2]) * (sec - st[i - 1][1]) / Math.max(1, st[i][0] - st[i - 1][1]); break; }
      }
      const sh = s.shapes[tr.shape]; if (!sh) continue;
      const p = at(sh, dist), r = s.routes[tr.route];
      out.push({
        id: `ctrain-scheduled:${tr.id}`, kind: 'lightrail', source: 'ctrain-scheduled', basis: 'scheduled',
        label: `CTrain ${r?.name.split(' - ')[0] ?? r?.short} to ${tr.head} (${LABEL})`, lat: p.lat, lon: p.lon, heading: Math.round(p.heading), t, expires: t + 60e3,
        props: { route: r?.short, line: r?.name, headsign: tr.head, dir: +tr.dir, color: COLOR[r?.short ?? ''], cars: 3, note: `${LABEL}: position worked out from the published timetable`, trip: tr.id },
      });
    }
  }
  return out;
}

let cache: Schedule | undefined;
export default defineAdapter({
  id: 'ctrain-scheduled',
  intervalMs: 10e3,
  staleAfterMs: 120e3,
  async poll(ctx) {
    cache ??= load(); if (!cache) throw new Error('no CTrain timetable: run CITY=calgary npm run bake');
    ctx.setEntities(positions(cache, Date.now()));
  },
});
