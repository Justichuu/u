// The version every app shows must be the one package.json declares; with no source and no git it must be vU and say why.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, copyFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";

const here = p => new URL("../" + p, import.meta.url);
const declared = "v" + JSON.parse(readFileSync(here("package.json"), "utf8")).version;
const run = (cmd, ...a) => execFileSync(cmd, a, { cwd: new URL("../", import.meta.url), encoding: "utf8" }).trim();

test("each command line app shows the declared version", () => {
  for (const out of [run("node", "u.js", "--version"), run("node", "why-cli.mjs", "--version"), run("python", "u.py", "--version"), run("python", "why.py", "--version"), run("python", "homunculi.py", "--version")])
    assert.ok(out.includes(declared + " (package.json)"), out);
});

test("each page shows the declared version in its footer", () => {
  for (const page of ["browser.html", "run.html", "uui.html"])
    assert.match(readFileSync(here(page), "utf8"), new RegExp(`<span class="ver" title="package.json">${declared.replaceAll(".", "\.")}</span>`), page);
});

test("with no declared version and no git it is vU with its reason", () => {
  const d = mkdtempSync(join(tmpdir(), "ver-"));
  copyFileSync(here("version.mjs"), join(d, "version.mjs"));
  const out = run("node", join(d, "version.mjs"));
  assert.match(out, /^vU \(no version declared and git unreadable/);
});
