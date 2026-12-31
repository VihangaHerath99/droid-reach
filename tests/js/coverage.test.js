import assert from "node:assert/strict";
import { test } from "node:test";

import { coverage } from "../../site/js/coverage.js";

const versions = [
  { version: "17", api: 37, share: 5.16 },
  { version: "16", api: 36, share: 21.39 },
  { version: "12", api: 31, share: 7.31 },
  { version: "5.0", api: 21, share: 0.01 },
];

test("SDK-001 a version equal to minSdk is counted, older ones are not", () => {
  assert.equal(coverage(versions, 36).covered, 26.55);
  assert.equal(coverage(versions, 32).covered, 26.55);
  assert.equal(coverage(versions, 31).covered, 33.86);
});

test("SDK-001 lowest and highest minSdk", () => {
  assert.equal(coverage(versions, 21).covered, 33.87);
  assert.equal(coverage(versions, 37).covered, 5.16);
  assert.equal(coverage(versions.slice(1), 37).covered, 0);
});

test("SDK-001 no data gives no coverage rather than zero", () => {
  assert.equal(coverage(null, 24), null);
});

test("SDK-004 unclassified share is not covered and its size is reported", () => {
  assert.deepEqual(coverage(versions, 21, 8.34), { covered: 33.87, unclassified: 8.34 });
});

test("SDK-004 a source without an unclassified share reports none", () => {
  assert.equal(coverage(versions, 21).unclassified, 0);
});
