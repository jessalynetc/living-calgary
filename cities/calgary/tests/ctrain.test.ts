import { describe, expect, it, vi } from 'vitest';
import { existsSync } from 'node:fs';
import adapter, { FILE, LABEL, load, positions, services } from '../adapters/transit/ctrain-scheduled.ts';

const s = load();
describe.skipIf(!existsSync(FILE))('CTrain scheduled feed (needs the baked timetable)', () => {
  it('puts trains on the line at Sunday noon, every one marked scheduled', () => {
    const e = positions(s!, Date.parse('2026-12-20T19:00:00Z'));
    expect(e.length).toBeGreaterThan(10);
    expect(e.every((x) => x.basis === 'scheduled' && x.label.includes(LABEL) && x.kind === 'lightrail')).toBe(true);
  });
  it('applies holiday exceptions: Christmas runs the Sunday service, not the weekday one', () => {
    const xmas = services(s!, '20261225');
    expect([...xmas].some((id) => /Sunday/.test(id))).toBe(true);
    expect([...xmas].some((id) => /LRTWK/.test(id))).toBe(false);
  });
  it('keeps running when every network request fails', async () => {
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(new Date('2026-12-20T19:00:00Z'));
    let got: unknown[] = [];
    const ctx: any = { json: async () => { throw new Error('offline'); }, text: async () => { throw new Error('offline'); }, buffer: async () => { throw new Error('offline'); }, setEntities: (l: unknown[]) => { got = l; } };
    await adapter.poll!(ctx);
    vi.useRealTimers();
    expect(got.length).toBeGreaterThan(10);
  });
});
