import { defineAdapter } from '../../../server/src/core/adapter.ts';

/** A feed Calgary does not use: it replaces the engine's feed of the same id and stays dormant, because it requires a
 * variable that is never set. It never polls and fetches nothing. */
export const off = (id: string) => defineAdapter({
  id, intervalMs: 24 * 3600e3, requires: ['CALGARY_FEED_DISABLED_NEVER_SET'],
  async poll() { /* turned off for Calgary */ },
});
