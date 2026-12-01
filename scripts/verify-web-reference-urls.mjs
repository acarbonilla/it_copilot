import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const fixtures = JSON.parse(readFileSync(new URL("../tests/web-reference-url-vectors.json", import.meta.url), "utf8"));
for (const { input, stored, browser = stored } of fixtures) {
  if (browser === null) {
    assert.throws(() => new URL(input), TypeError, input);
    continue;
  }
  const parsed = new URL(input);
  parsed.hash = "";
  assert.equal(parsed.href, browser, input);
  if (stored !== null) assert.equal(new URL(stored).href, stored, input);
}
console.log(`Verified ${fixtures.length} WHATWG URL vectors.`);
