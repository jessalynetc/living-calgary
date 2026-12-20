import { describe, expect, it } from 'vitest';
import { loadAdapters } from '../../../server/src/core/load.ts';
import calgary, { allowed, gate, PERSONAL } from '../adapters/air/aircraft.ts';

describe('calgary aircraft personal-use switch', () => {
  it('is the feed the city loads, and requires the switch', async () => {
    const a = (await loadAdapters()).find((x) => x.id === 'aircraft')!;
    expect(a).toBe(calgary); expect(a.requires).toEqual([PERSONAL]);
  });
  it('does nothing unless the switch is exactly 1', async () => {
    let fetched = 0; const ctx: any = { secret: (k: string) => (k === PERSONAL ? '0' : undefined), json: async () => { fetched++; return {}; }, setEntities() {} };
    await calgary.poll!(ctx); expect(fetched).toBe(0);
  });
  it('lets only adsb.fi and the CC0 route tables through; adsb.lol is refused', async () => {
    expect(allowed('https://opendata.adsb.fi/api/v3/lat/51/lon/-114/dist/40')).toBe(true);
    expect(allowed('https://raw.githubusercontent.com/vradarserver/standing-data/main/airlines/schema-01/airlines.csv')).toBe(true);
    expect(allowed('https://api.adsb.lol/v2/point/51/-114/40')).toBe(false);
    const g = gate({ json: async () => ({}), secret: () => 'adsb.lol' } as any);
    await expect(g.json('https://api.adsb.lol/v2/point/51/-114/40')).rejects.toThrow(/not an approved/);
    expect(g.secret('AIRCRAFT_PROVIDER')).toBeUndefined();
  });
});
