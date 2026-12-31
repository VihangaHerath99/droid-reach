import assert from "node:assert/strict";
import { test } from "node:test";

import { percent } from "../../site/js/render.js";

test("SDK-004 a tiny share is not shown as zero", () => {
  assert.equal(percent(0.01), "<0.1%");
  assert.equal(percent(0), "0.0%");
  assert.equal(percent(0.05), "0.1%");
});
