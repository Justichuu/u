// A port's own `match` line has to be measured. Break one rule in each and it must say 0.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync, execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, symlinkSync, unlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { createU } from "../u.mjs";

const root = fileURLToPath(new URL("..", import.meta.url));
const has = (cmd, args) => !spawnSync(cmd, args, { input: "" }).error;
const python = [process.env.U_PYTHON, "python3", "python"].find(p => p && has(p, ["--version"]));
const sqlite = "import sqlite3,sys\ns=open(sys.argv[1],encoding='utf-8').read()\na,b=s.split('\\nWITH ',1)\nc=sqlite3.connect(':memory:')\nc.executescript(a)\nprint(c.execute('WITH '+b).fetchone()[0])";
const ports = [
  ["u.sed", "s/Au[1u]/u/g", "s/Au[1u]/1/g", f => ["sed", ["-nf", f]], () => has("sed", ["p"])],
  ["u.bc", "if (a == 2) return (2);", "if (a == 2) return (0);", f => ["bc", ["-q", f]], () => has("bc", ["-q"])],
  ["u.sql", " CHECK (length(trim(why)) > 0)", "", f => [python, ["-c", sqlite, f]], () => Boolean(python)],
];

const scratch = use => {
  const dir = mkdtempSync(join(tmpdir(), "u-ports-"));
  try { return use(dir); } finally { rmSync(dir, { recursive: true, force: true }); }
};

for (const [name, from, to, command, available] of ports) {
  test(`${name} measures its own match`, t => {
    if (!available()) return t.skip("runtime not found");
    const source = readFileSync(join(root, name), "utf8");
    assert.ok(source.includes(from));
    const run = text => scratch(dir => {
      const file = join(dir, name);
      writeFileSync(file, text);
      const [cmd, args] = command(file);
      return execFileSync(cmd, args, { input: "\n", encoding: "utf8" });
    });
    assert.match(run(source), /^tape +01u10u000u0u11110u1uu1\r?\nknown +01u10u000u0u11110u1uu1\r?\nmatch +1\r?\nall is +u\r?\nand isn't +u/);
    assert.match(run(source.replace(from, to)), /^match +0/m);
  });
}

test("u.js prints its tape when it is reached through a link", t => scratch(dir => {
  const link = join(dir, "linked");
  try { symlinkSync(root, link, "junction"); } catch { return t.skip("links are not available here"); }
  try {
    for (const flags of [[], ["--preserve-symlinks-main"], ["--preserve-symlinks", "--preserve-symlinks-main"]])
      assert.match(execFileSync(process.execPath, [...flags, join(link, "u.js")], { encoding: "utf8" }), /match +1/, flags.join(" "));
  } finally { unlinkSync(link); }   // the link first, so clearing the folder can never reach the repository
}));

test("why.py answers as why.js does with whole-number names and on a console that is not UTF-8", t => {
  if (!python) return t.skip("runtime not found");
  // Raw text: JSON.stringify would sort the names before Python saw them.
  const input = `[["witnesses",{"b":"1","10":"0","2":"1","02":"0"}],["witnesses",{"${"9".repeat(5000)}":"1","3":"1"}],"is the ドア open?","half \\ud800"]`;
  const ask = (cmd, file) => execFileSync(cmd, [file], { cwd: root, input, encoding: "utf8", env: { ...process.env, PYTHONIOENCODING: "cp1252" } }).trim();
  assert.equal(ask(python, "why.py"), ask(process.execPath, "why-cli.mjs"));
});

test("an old unregister leaves the adapter that took its name alone", async () => {
  const u = await createU(), adapter = () => ({ send: () => ({ state: "1", evidence: "sent" }) });
  const first = u.register("rod", adapter());
  first();
  u.register("rod", adapter());
  first();
  assert.deepEqual(u.state().channels, ["text", "rod"]);
  const v = await createU(), same = adapter(), old = v.register("rod", same);
  old();
  v.register("rod", same);   // the same object again is still a new registration
  old();
  assert.deepEqual(v.state().channels, ["text", "rod"]);
});
