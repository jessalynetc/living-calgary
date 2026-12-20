import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { aboutText } from '../shared/city.ts';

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
});
