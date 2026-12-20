import { defineAdapter, ts } from '../../../../server/src/core/adapter.ts';

/**
 * Current weather for Calgary, observed by Environment and Climate Change Canada's automatic station CALGARY INT'L CS
 * (MSC id 3031094), about 8.6 km north-east of the model's centre, through the MSC GeoMet SWOB real-time API.
 * It is an observation at the airport, not at Downtown, which the sources line says. The station reports no cloud
 * cover or visibility, so those are left out and the condition is only what the precipitation and temperature show.
 * Replaces the engine's model-based feed of the same id.
 */
export const SWOB = 'https://api.weather.gc.ca/collections/swob-realtime/items?f=json&msc_id-value=3031094&sortby=-date_tm-value&limit=1';
export const BASIS = "ECCC SWOB, observed at Calgary Int'l CS (8.6 km NE)";
type Wx = 'clear' | 'cloudy' | 'fog' | 'rain' | 'snow' | 'sleet' | 'thunder';
const num = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? v : undefined);
const first = (p: any, ks: string[]) => { for (const k of ks) { const v = num(p?.[k]); if (v !== undefined) return v; } return undefined; };
const r = (v: number | undefined, n = 1) => (v === undefined ? undefined : Math.round(v * 10 ** n) / 10 ** n);

/** One SWOB record → the weather the scene reads. Wind arrives in km/h, snow depth in cm, precipitation in mm per 10 min. */
export function fromSwob(p: any) {
  const t = ts(p?.['date_tm-value'] ?? p?.obs_date_tm); if (!t) return undefined;
  const tempC = num(p.air_temp), kmh = first(p, ['avg_wnd_spd_10m_pst2mts', 'avg_wnd_spd_10m_pst10mts', 'avg_wnd_spd_10m_pst1mt']);
  const gust = first(p, ['max_wnd_spd_10m_pst10mts', 'max_wnd_spd_10m_pst1mt']), p10 = first(p, ['pcpn_amt_pst10mts']);
  const snowCm = first(p, ['snw_dpth', 'avg_snw_dpth_pst5mts']);
  const precipMmH = p10 === undefined ? undefined : p10 * 6;
  const wx: Wx | undefined = precipMmH && precipMmH > 0 ? (tempC !== undefined && tempC <= 0 ? 'snow' : tempC !== undefined && tempC < 2 ? 'sleet' : 'rain') : undefined;
  const out: Record<string, unknown> = {
    tempC: r(tempC), humidity: r(first(p, ['rel_hum', 'avg_rel_hum_pst1hr']), 0),
    windMps: r(kmh === undefined ? undefined : kmh / 3.6), windDir: r(first(p, ['avg_wnd_dir_10m_pst2mts', 'avg_wnd_dir_10m_pst10mts', 'avg_wnd_dir_10m_pst1mt']), 0),
    gustMps: r(gust === undefined ? undefined : gust / 3.6), pressureHpa: r(first(p, ['mslp', 'stn_pres'])),
    precipMmH: r(precipMmH, 2), snowDepthM: r(snowCm === undefined ? undefined : snowCm / 100, 3),
    wx, text: wx ? { snow: 'Snow', sleet: 'Sleet', rain: 'Rain' }[wx as 'snow'] : undefined, sources: [BASIS],
  };
  return { t, out: Object.fromEntries(Object.entries(out).filter(([, v]) => v !== undefined && v !== null)) };
}

export default defineAdapter({
  id: 'weather-now',
  intervalMs: 5 * 60e3,
  staleAfterMs: 30 * 60e3,
  async poll(ctx) {
    const d = await ctx.json<any>(SWOB);
    const o = fromSwob(d?.features?.[0]?.properties); if (!o) throw new Error('no current SWOB observation');
    ctx.env('weather', o.out, o.t, 'observed');
  },
});
