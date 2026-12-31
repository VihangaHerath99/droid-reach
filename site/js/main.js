// Loads the data, keeps the choices in the page link and redraws on every change.
import { render } from "./render.js";
import { MIN_SDKS, parseState, toQuery } from "./state.js";

const NAMES = {
  21: "5.0", 22: "5.1", 23: "6.0", 24: "7.0", 25: "7.1", 26: "8.0", 27: "8.1", 28: "9", 29: "10", 30: "11",
  31: "12", 32: "12L", 33: "13", 34: "14", 35: "15", 36: "16", 37: "17",
};

const find = (selector) => document.querySelector(selector);
const panel = (name) => find(`[data-testid="${name}"]`);

async function load(path) {
  try {
    const response = await fetch(path);
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

async function start() {
  const [index, google] = await Promise.all([load("data/index.json"), load("data/google.json")]);
  if (!index) {
    find("#error").textContent = "The data could not be loaded. Please try again later.";
    find("#error").hidden = false;
    return;
  }

  const panels = {
    coverageStatcounter: panel("coverage-statcounter"),
    coverageGoogle: panel("coverage-google"),
    versionsStatcounter: panel("versions-statcounter"),
    versionsGoogle: panel("versions-google"),
    screens: panel("screens"),
  };
  const region = find("#region");
  const device = find("#device");
  const minSdk = find("#min-sdk");
  region.append(...index.regions.map((r) => new Option(r.name, r.code)));
  minSdk.append(...MIN_SDKS.map((level) => new Option(`${level} (Android ${NAMES[level]})`, level)));

  const state = parseState(location.search, index.regions.map((r) => r.code));
  region.value = state.region;
  minSdk.value = state.minSdk;
  device.querySelector(`[value="${state.device}"]`).checked = true;

  let latest = 0;
  async function update() {
    const request = ++latest;
    const regional = await load(`data/sc/${encodeURIComponent(state.region)}.json`);
    if (request !== latest) return; // a newer choice was made while loading
    const regionName = index.regions.find((r) => r.code === state.region).name;
    render(panels, { state, regionName, period: index.period, regional, google });
    document.documentElement.dataset.ready = "true";
  }

  find("#controls").addEventListener("change", () => {
    state.region = region.value;
    state.device = device.querySelector(":checked").value;
    state.minSdk = Number(minSdk.value);
    history.replaceState(null, "", toQuery(state));
    update();
  });
  for (const control of [region, device, minSdk]) control.disabled = false;
  await update();
}

start();
