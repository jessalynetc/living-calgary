import { off } from '../_off.ts';

/**
 * Boston-era extras turned off for Calgary (LC-025). Each needs a host the living-calgary environment does not allow
 * and is not part of Calgary's v1 layers. `aircraft` is off until its data terms are confirmed for a public,
 * non-commercial site (LC-026); remove it from this list to turn it on.
 */
export default [off('aircraft'), off('celestrak'), off('usgs-earthquakes'), off('inaturalist'), off('jpl-close-approaches')];
