// The visitor's choices and how they are kept in the page link.
export const DEFAULTS = Object.freeze({ region: "ww", device: "phone", minSdk: 24 });
export const DEVICES = ["phone", "tablet"];
export const MIN_SDKS = Array.from({ length: 17 }, (_, index) => 21 + index);

/** Read the choices from a query string. Unknown values fall back to the default, each on its own. */
export function parseState(search, regionCodes) {
  const params = new URLSearchParams(search);
  const region = params.get("region");
  const device = params.get("device");
  const minSdk = MIN_SDKS.find((level) => String(level) === params.get("minSdk"));
  return {
    region: regionCodes.includes(region) ? region : DEFAULTS.region,
    device: DEVICES.includes(device) ? device : DEFAULTS.device,
    minSdk: minSdk ?? DEFAULTS.minSdk,
  };
}

export function toQuery({ region, device, minSdk }) {
  return `?${new URLSearchParams({ region, device, minSdk })}`;
}
