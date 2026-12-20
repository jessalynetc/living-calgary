import { defineAdapter } from '../../../../server/src/core/adapter.ts';

/**
 * Calgary is inland: no ships, no harbour (LC-020, marine off). These replace the engine's three AIS feeds by id and
 * stay dormant, because they require a variable that is never set. They never poll and fetch nothing.
 */
const off = (id: string) => defineAdapter({
  id, intervalMs: 24 * 3600e3, requires: ['CALGARY_MARINE_DISABLED_NEVER_SET'],
  async poll() { /* marine is off for Calgary */ },
});
export default [off('aisstream'), off('aishub'), off('openwaters')];
