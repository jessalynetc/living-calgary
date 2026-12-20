import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { aboutText, legendRows, LEGEND_DEFAULT, applyAtmosphere, check } from '../shared/city.ts';

// The About paragraph exactly as it read before cities could write their own (kept literal on purpose).
const BEFORE = (d: string) => `${d} The trains, buses, ferries and planes are real and moving where they were last reported, a few seconds behind. The sun, tide and weather follow the real ones.`;

describe('About text per city', () => {
  for (const id of ['boston', 'seattle']) {
    it(`leaves ${id} exactly as before`, () => {
      const c = JSON.parse(readFileSync(new URL(`../cities/${id}/city.json`, import.meta.url), 'utf8'));
      expect(c.text?.about).toBeUndefined(); expect(c.text?.aboutIf).toBeUndefined(); expect(c.text?.creditsIf).toBeUndefined();
      expect(aboutText(c.text ?? {}, () => true, c.description)).toBe(BEFORE(c.description));
    });
  }
  it('uses a city text and adds sentences only for running feeds', () => {
    const t = { about: 'Own text.', aboutIf: { aircraft: 'Planes too.' } };
    expect(aboutText(t, () => false, 'x')).toBe('Own text.');
    expect(aboutText(t, (id) => id === 'aircraft', 'x')).toBe('Own text. Planes too.');
  });
  it('keeps the engine legend unless a city rewords a row', () => {
    for (const id of ['boston', 'seattle']) {
      const c = JSON.parse(readFileSync(new URL(`../cities/${id}/city.json`, import.meta.url), 'utf8'));
      expect(c.text?.legend).toBeUndefined(); expect(legendRows(c.text ?? {})).toEqual(LEGEND_DEFAULT);
    }
    expect(LEGEND_DEFAULT[2]).toEqual(['scheduled', 'Scheduled', 'published, not confirmed']);
    const r = legendRows({ legend: { scheduled: ['Scheduled, not live', 'from the timetable'], simulated: 'x' } });
    expect(r[2]).toEqual(['scheduled', 'Scheduled, not live', 'from the timetable']); expect(r[4]).toEqual(['simulated', 'Simulated', 'x']); expect(r[0]).toEqual(LEGEND_DEFAULT[0]);
  });
  it('E7: leaves Boston and Seattle air exactly as the engine makes it', () => {
    const v = { fogDen: 0.000016, haze: 0.2, fogCol: [0.66, 0.67, 0.68] as [number, number, number], exposure: 1.56 };
    for (const id of ['boston', 'seattle']) {
      const c = JSON.parse(readFileSync(new URL(`../cities/${id}/city.json`, import.meta.url), 'utf8'));
      expect(c.atmosphere).toBeUndefined(); expect(applyAtmosphere(c.atmosphere, v)).toBe(v);
    }
    const a = applyAtmosphere({ fog: 0.5, fogTint: [0.9, 1, 1.1], exposure: 0.9 }, v);
    expect(a.fogDen).toBeCloseTo(0.000008); expect(a.haze).toBeCloseTo(0.1); expect(a.fogCol[2]).toBeCloseTo(0.748); expect(a.exposure).toBeCloseTo(1.404);
    expect(applyAtmosphere({ fog: 4 }, { ...v, haze: 0.5 }).haze).toBe(0.9);
    const base = JSON.parse(readFileSync(new URL('../cities/boston/city.json', import.meta.url), 'utf8'));
    expect(() => check({ ...base, atmosphere: { fog: -1 } }, 'boston')).toThrow(); expect(() => check({ ...base, atmosphere: { fogTint: [1, 1] } }, 'boston')).toThrow();
  });
});
