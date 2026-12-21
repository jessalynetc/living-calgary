import { describe, expect, it } from 'vitest';
import { fromSwob, BASIS, INFERRED } from '../adapters/env/weather.ts';

describe('calgary weather (SWOB)', () => {
  it('converts km/h, cm and mm per 10 min, and keeps the station basis', () => {
    const o = fromSwob({ 'date_tm-value': '2026-12-20T04:28:00.000Z', air_temp: -5, rel_hum: 44, avg_wnd_spd_10m_pst2mts: 36, avg_wnd_dir_10m_pst2mts: 291, stn_pres: 881.9, snw_dpth: 12, pcpn_amt_pst10mts: 0.5 })!;
    expect(o.out).toMatchObject({ tempC: -5, humidity: 44, windMps: 10, windDir: 291, pressureHpa: 881.9, snowDepthM: 0.12, precipMmH: 3, wx: 'snow', snowMmH: 30, sources: [BASIS, INFERRED] });
    expect(o.t).toBe(Date.parse('2026-12-20T04:28:00Z'));
  });
  it('claims no sky condition without precipitation, and drops missing values', () => {
    const o = fromSwob({ 'date_tm-value': '2026-12-20T04:28:00.000Z', air_temp: 3, pcpn_amt_pst10mts: 0, avg_wnd_spd_10m_pst2mts: null })!;
    expect(o.out.wx).toBeUndefined(); expect('windMps' in o.out).toBe(false); expect('cloud' in o.out).toBe(false);
  });
  it('rejects a record without a time', () => { expect(fromSwob({ air_temp: 1 })).toBeUndefined(); });
  it('uses the past-hour total when the 10-minute gauge reads 0 in snow, and marks what it infers (2026-12-21 record)', () => {
    const o = fromSwob({ 'date_tm-value': '2026-12-21T17:28:00.000Z', air_temp: -7.9, rel_hum: 100, snw_dpth: 17, pcpn_amt_pst10mts: 0, pcpn_amt_pst1hr: 0.4 })!;
    expect(o.out).toMatchObject({ precipMmH: 0.4, wx: 'snow', text: 'Heavy snow', snowMmH: 4, cloud: 0.98, visibilityM: 3500, snowDepthM: 0.17, sources: [BASIS, INFERRED] });
    expect(o.out.estimated).toEqual(['cloud', 'snowMmH', 'visibilityM', 'precipMmH (past-hour total)']);
  });
  it('tells light from heavy snow', () => {
    const at = (h: number) => fromSwob({ 'date_tm-value': '2026-12-21T17:28:00.000Z', air_temp: -10, pcpn_amt_pst10mts: 0, pcpn_amt_pst1hr: h })!.out as any;
    const light = at(0.1), heavy = at(1);
    expect(light.text).toBe('Light snow'); expect(heavy.text).toBe('Heavy snow');
    expect(light.snowMmH).toBeLessThan(heavy.snowMmH); expect(light.visibilityM).toBeGreaterThan(heavy.visibilityM); expect(light.cloud).toBeGreaterThanOrEqual(0.9);
  });
  it('infers nothing when it is dry', () => {
    const o = fromSwob({ 'date_tm-value': '2026-12-21T17:28:00.000Z', air_temp: -7, pcpn_amt_pst10mts: 0, pcpn_amt_pst1hr: 0 })!.out;
    expect(o.cloud).toBeUndefined(); expect(o.snowMmH).toBeUndefined(); expect(o.estimated).toBeUndefined(); expect(o.sources).toEqual([BASIS]);
  });
});
