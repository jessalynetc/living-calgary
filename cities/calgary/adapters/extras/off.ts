import { off } from '../_off.ts';

/**
 * Boston-era extras turned off for Calgary (LC-025). Each needs a host the living-calgary environment does not allow
 * and is not part of Calgary's v1 layers. Aircraft has its own personal-use switch (cities/calgary/adapters/air).
 */
export default [off('celestrak'), off('usgs-earthquakes'), off('inaturalist'), off('jpl-close-approaches')];
