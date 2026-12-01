// The version every app shows must be the one package.json declares; with no source and no git it must be vU and say why.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, copyFileSync, mkdirSync, rmSync, symlinkSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";

const here = p => new URL("../" + p, import.meta.url);
const declared = "v" + JSON.parse(readFileSync(here("package.json"), "utf8")).version;
const run = (cmd, ...a) => execFileSync(cmd, a, { cwd: new URL("../", import.meta.url), encoding: "utf8" }).trim();

function resolvePython() {
  for (const cmd of [process.env.U_PYTHON, "python3", "python"].filter(Boolean)) {
    try {
      execFileSync(cmd, ["--version"], { stdio: "ignore" });
      return cmd;
    } catch { /* try next candidate */ }
  }
  throw new Error("Python runtime not found; set U_PYTHON or install python3/python.");
}

test("each command line app shows the declared version", () => {
  const py = resolvePython();
  for (const out of [run(process.execPath, "u.js", "--version"), run(process.execPath, "why-cli.mjs", "--version"), run(py, "u.py", "--version"), run(py, "why.py", "--version"), run(py, "homunculi.py", "--version")])
    assert.ok(out.includes(declared + " (package.json)"), out);
});

test("each page shows the declared version in its footer", () => {
  for (const page of ["browser.html", "run.html", "uui.html"])
    assert.match(readFileSync(here(page), "utf8"), new RegExp(`<span class="ver" title="package.json">${declared.replaceAll(".", "\\.")}</span>`), page);
});

test("with no declared version and no git it is vU with its reason", () => {
  const d = mkdtempSync(join(tmpdir(), "ver-"));
  try {
    const real = join(d, "real");
    const link = join(d, "link");
    mkdirSync(real);
    symlinkSync(real, link, process.platform === "win32" ? "junction" : "dir");
    copyFileSync(here("version.mjs"), join(real, "version.mjs"));
    for (const p of [join(real, "version.mjs"), join(link, "version.mjs")]) {
      const out = run(process.execPath, p);
      assert.match(out, /^vU \(no version declared and git unreadable/);
    }
  } finally {
    rmSync(d, { recursive: true, force: true });
  }
});
