import { describe, expect, it } from 'vitest';
import { fromSwob, BASIS } from '../adapters/env/weather.ts';

describe('calgary weather (SWOB)', () => {
  it('converts km/h, cm and mm per 10 min, and keeps the station basis', () => {
    const o = fromSwob({ 'date_tm-value': '2026-12-20T04:28:00.000Z', air_temp: -5, rel_hum: 44, avg_wnd_spd_10m_pst2mts: 36, avg_wnd_dir_10m_pst2mts: 291, stn_pres: 881.9, snw_dpth: 12, pcpn_amt_pst10mts: 0.5 })!;
    expect(o.out).toMatchObject({ tempC: -5, humidity: 44, windMps: 10, windDir: 291, pressureHpa: 881.9, snowDepthM: 0.12, precipMmH: 3, wx: 'snow', sources: [BASIS] });
    expect(o.t).toBe(Date.parse('2026-12-20T04:28:00Z'));
  });
  it('claims no sky condition without precipitation, and drops missing values', () => {
    const o = fromSwob({ 'date_tm-value': '2026-12-20T04:28:00.000Z', air_temp: 3, pcpn_amt_pst10mts: 0, avg_wnd_spd_10m_pst2mts: null })!;
    expect(o.out.wx).toBeUndefined(); expect('windMps' in o.out).toBe(false); expect('cloud' in o.out).toBe(false);
  });
  it('rejects a record without a time', () => { expect(fromSwob({ air_temp: 1 })).toBeUndefined(); });
});
