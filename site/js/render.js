// Draws the figures. All text from data files is inserted as text, never as HTML.
import { coverage } from "./coverage.js";

const STATCOUNTER_VERSIONS = "https://gs.statcounter.com/android-version-market-share";
const STATCOUNTER_SCREENS = "https://gs.statcounter.com/screen-resolution-stats";

export const percent = (share) => (share > 0 && share < 0.05 ? "<0.1%" : `${share.toFixed(1)}%`);

function element(tag, properties = {}, ...children) {
  const node = Object.assign(document.createElement(tag), properties);
  node.append(...children);
  return node;
}

function formatDate(iso, options) {
  return new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-US", { timeZone: "UTC", ...options });
}

function source(name, url, period) {
  return element("p", { className: "source" }, "Source: ", element("a", { href: url }, name), ` · ${period}`);
}

const statcounterSource = (url, period) =>
  source("StatCounter", url, formatDate(`${period}-01`, { month: "long", year: "numeric" }));

const googleSource = (google) =>
  google &&
  source("Google", google.source, `updated ${formatDate(google.updated, { month: "long", day: "numeric", year: "numeric" })}`);

function show(panel, heading, ...content) {
  panel.replaceChildren(element("h3", {}, heading), ...content.filter(Boolean));
}

const note = (text) => element("p", { className: "note" }, text);

function table(headings, rows) {
  const head = element("tr", {}, ...headings.map((text) => element("th", { scope: "col" }, text)));
  return element("table", {}, element("thead", {}, head), element("tbody", {}, ...rows));
}

/** A share with a bar scaled to the largest share in its table. */
function shareCell(share, largest, muted) {
  const bar = element("span", { className: muted ? "bar muted" : "bar" });
  bar.style.width = `${largest ? (share / largest) * 100 : 0}%`;
  bar.ariaHidden = "true";
  return element("td", { className: "share" }, element("span", { className: "value" }, percent(share)),
    element("span", { className: "track" }, bar));
}

function versionTable(versions, minSdk) {
  const largest = Math.max(...versions.map((v) => v.share));
  return table(["Version", "API", "Share", "Reached"], versions.map((v) =>
    element("tr", {},
      element("td", {}, `Android ${v.version}`),
      element("td", {}, String(v.api)),
      shareCell(v.share, largest, v.api < minSdk),
      element("td", {}, v.api >= minSdk ? "Yes" : "No"))));
}

function coverageContent(result, minSdk, meaning) {
  return [
    element("p", { className: "figure" }, percent(result.covered)),
    element("p", {}, `${meaning} run API ${minSdk} or higher.`),
    result.unclassified > 0 &&
      note(`${percent(result.unclassified)} could not be matched to an API level and is not counted.`),
  ];
}

/** `regional` is the chosen region's file, or null if it could not be loaded. */
export function render(panels, { state, regionName, period, regional, google }) {
  const { device, minSdk } = state;
  const data = regional?.[device];
  const missing = (what) =>
    note(regional ? `There is no data: StatCounter has no ${what} for ${device}s here.` : "There is no data: it could not be loaded.");

  const statcounterHeading = `StatCounter · ${regionName} · ${device}s`;
  const reach = data && coverage(data.versions, minSdk, data.other);
  show(panels.coverageStatcounter, statcounterHeading,
    ...(reach ? coverageContent(reach, minSdk, `of ${device} web page views`) : [missing("version data")]),
    statcounterSource(STATCOUNTER_VERSIONS, period));

  const googleHeading = "Google · Global · not split by device type";
  const noGoogle = () => note("There is no data from Google at the moment.");
  const googleReach = google && coverage(google.versions, minSdk);
  show(panels.coverageGoogle, googleHeading,
    ...(googleReach ? coverageContent(googleReach, minSdk, "of active devices") : [noGoogle()]),
    googleSource(google));

  show(panels.versionsStatcounter, statcounterHeading,
    data?.versions ? versionTable(data.versions, minSdk) : missing("version data"),
    data?.other > 0 && note(`Not matched to an API level: ${percent(data.other)}`),
    statcounterSource(STATCOUNTER_VERSIONS, period));

  show(panels.versionsGoogle, googleHeading,
    google ? versionTable(google.versions, minSdk) : noGoogle(),
    googleSource(google));

  const screens = data?.screens;
  const largest = screens ? Math.max(...screens.map((s) => s.share)) : 0;
  show(panels.screens, statcounterHeading,
    screens && note("These are sizes reported by browsers, not physical pixels."),
    screens
      ? table(["Size", "Share"], screens.map((s) =>
          element("tr", {}, element("td", {}, s.size), shareCell(s.share, largest, false))))
      : missing("screen size data"),
    screens && note(`${percent(data.screensOther)} is not listed individually.`),
    statcounterSource(STATCOUNTER_SCREENS, period));
}
