import assert from "node:assert/strict";
import { readFileSync, statSync } from "node:fs";
import { test } from "node:test";
import { CHARACTERS, FONTS, GROUPS, codePoint, snippet } from "../src/lib/fonts.ts";

const file = (path: string) => new URL(`../${path}`, import.meta.url);

test("the sizes on the page are those of the files", () => {
  for (const { name, woff2 } of Object.values(FONTS)) {
    assert.equal(statSync(file(`public/fonts/${name}.woff2`)).size, woff2);
    assert.equal(readFileSync(file(`public/fonts/${name}.woff2`)).subarray(0, 4).toString("latin1"), "wOF2");
    assert.ok(readFileSync(file(`public/fonts/${name}.zip`)).includes("OFL.txt"), "the license belongs into the archive");
  }
});

test("the license names the authors of Poppins and the changes", () => {
  const license = readFileSync(file("font-source/OFL.txt"), "utf8");
  assert.match(license, /Copyright 2020 The Poppins Project Authors/);
  assert.match(license, /Modified as BeneHack and BeneComic by Benedikt Pankratz/);
  assert.match(license, /SIL OPEN FONT LICENSE Version 1\.1/);
});

test("the CSS to copy is the CSS of the headline", () => {
  const styles = readFileSync(file("src/styles.css"), "utf8");
  for (const font of Object.values(FONTS)) {
    for (const look of font.looks) {
      const rule = new RegExp(`\\.look-${look.id} \\{([^}]*)\\}`).exec(styles)?.[1]?.trim().split(/;\s*/).filter(Boolean);
      assert.deepEqual(rule, look.css.map(([property, value]) => `${property}: ${value}`), look.id);
      assert.ok(snippet(font, look).includes(`font-family: "${font.name}", sans-serif;`));
    }
  }
});

test("every character is in exactly one group", () => {
  assert.equal(GROUPS.reduce((sum, { characters }) => sum + characters.length, 0), CHARACTERS.length);
  assert.equal(new Set(CHARACTERS).size, CHARACTERS.length);
  assert.equal(GROUPS[0]!.characters.length, 52);
  for (const character of "0123456789ÄÖÜäöüßŁőşÆ€★✓→") assert.ok(CHARACTERS.includes(character), character);
  assert.equal(codePoint("ß"), "U+00DF");
});
