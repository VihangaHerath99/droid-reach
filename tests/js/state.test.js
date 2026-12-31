import assert from "node:assert/strict";
import { test } from "node:test";

import { DEFAULTS, MIN_SDKS, parseState, toQuery } from "../../site/js/state.js";

const REGIONS = ["ww", "IN", "LK", "US"];
const parse = (query) => parseState(query, REGIONS);

test("VIEW-002 every listed region can be chosen", () => {
  for (const region of REGIONS) assert.equal(parse(`?region=${region}`).region, region);
});

test("VIEW-004 each choice appears in the link", () => {
  const query = toQuery({ region: "LK", device: "tablet", minSdk: 29 });
  assert.equal(query, "?region=LK&device=tablet&minSdk=29");
});

test("VIEW-004 reopening the link restores all three choices", () => {
  for (const state of [DEFAULTS, { region: "LK", device: "tablet", minSdk: 37 }]) {
    assert.deepEqual(parse(toQuery(state)), state);
  }
});

test("VIEW-005 no choices means Worldwide, phone, minSdk 24", () => {
  assert.deepEqual(parse(""), { region: "ww", device: "phone", minSdk: 24 });
});

test("VIEW-005 unknown values fall back to the default", () => {
  const bad = {
    region: ["ZZ", "lk", "", "<script>", "__proto__"],
    device: ["watch", "Phone", "", "<b>"],
    minSdk: ["20", "38", "abc", "", "24.5", "0x1d", " 29", "-29", "<i>"],
  };
  for (const [name, values] of Object.entries(bad)) {
    for (const value of values) {
      const query = `?${name}=${encodeURIComponent(value)}`;
      assert.equal(parse(query)[name], DEFAULTS[name], query);
    }
  }
});

test("VIEW-005 other valid choices are kept when one is unknown", () => {
  assert.deepEqual(parse("?region=ZZ&device=tablet&minSdk=29"), { region: "ww", device: "tablet", minSdk: 29 });
  assert.deepEqual(parse("?region=LK&device=tv&minSdk=99&x=1"), { region: "LK", device: "phone", minSdk: 24 });
});

test("VIEW-005 the offered minSdk values run from 21 to 37", () => {
  assert.equal(MIN_SDKS[0], 21);
  assert.equal(MIN_SDKS.at(-1), 37);
  assert.equal(MIN_SDKS.length, 17);
});
