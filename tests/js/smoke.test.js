import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";

test("smoke: the page loads its script as a module", async () => {
  const html = await readFile(new URL("../../site/index.html", import.meta.url), "utf8");
  assert.match(html, /<script type="module" src="js\/main\.js">/);
});
