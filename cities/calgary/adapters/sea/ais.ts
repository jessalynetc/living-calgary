import { off } from '../_off.ts';

/** Calgary is inland: no ships, no harbour (LC-020, marine off). The engine's three AIS feeds stay dormant. */
export default [off('aisstream'), off('aishub'), off('openwaters')];
