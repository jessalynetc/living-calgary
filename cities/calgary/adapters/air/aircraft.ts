import { defineAdapter, type AdapterContext } from '../../../../server/src/core/adapter.ts';
import engine from '../../../../server/src/adapters/air/aircraft.ts';

/**
 * Aircraft around Calgary, for the owner's personal, local use only (LC-029). adsb.fi's open data is "for personal,
 * non-commercial use only", so this feed is OFF unless the server is started with CALGARY_AIRCRAFT_PERSONAL=1, and it
 * must stay off in any public deployment until adsb.fi gives written permission (LC-030).
 *
 * It runs the engine's aircraft feed with one difference: requests may go only to adsb.fi and to the CC0 route tables
 * on raw.githubusercontent.com. The engine's adsb.lol fallback (terms unknown, not approved) and any other host are
 * refused before they leave the server.
 */
export const PERSONAL = 'CALGARY_AIRCRAFT_PERSONAL';
export const ALLOWED = [/^https:\/\/opendata\.adsb\.fi\//, /^https:\/\/raw\.githubusercontent\.com\/vradarserver\/standing-data\//];
export const allowed = (url: string) => ALLOWED.some((re) => re.test(url));

/** The context the engine feed sees: same as ours, but only allowed hosts, and no provider switch. */
export function gate(ctx: AdapterContext): AdapterContext {
  const check = (url: string) => { if (!allowed(url)) throw new Error(`blocked for Calgary: ${new URL(url).host} is not an approved aircraft source`); };
  return new Proxy(ctx, {
    get(t, k, r) {
      if (k === 'json' || k === 'text' || k === 'buffer') return async (url: string, o?: any) => { check(url); return (t as any)[k](url, o); };
      if (k === 'secret') return () => undefined;
      return Reflect.get(t, k, r);
    },
  });
}

export default defineAdapter({
  id: 'aircraft',
  intervalMs: engine.intervalMs,
  staleAfterMs: engine.staleAfterMs,
  requires: [PERSONAL],
  optional: [],
  async poll(ctx) { if (ctx.secret(PERSONAL) !== '1') return; await engine.poll!(gate(ctx)); },
});
