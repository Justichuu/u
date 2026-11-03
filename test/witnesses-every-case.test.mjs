// AAA for witnesses(): ANY AND ALL. Every way one to five named witnesses can answer (1, 0, or a question left u)
// is checked, each case alone (ANY) and every case there is (ALL), against the rule as written, not against the
// code's own helpers: 1 only when every witness says 1, 0 only when every one says 0, u otherwise, never a vote; a u
// that someone did answer says who said what. Then the same list goes through why.js and why.py, compared byte for byte.
// Justichuu, 26 Oct 2026: "Triple AAA = ANY AND ALL", "Strong is proven strong".
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { answer } from "../why.js";

const cwd = fileURLToPath(new URL("..", import.meta.url));
const cases = [];
for (let n = 1; n <= 5; n++) {
  for (let k = 0; k < 3 ** n; k++) {
    const said = {};
    for (let i = 0, rest = k; i < n; i++, rest = Math.floor(rest / 3)) said[`w${i + 1}`] = ["1", "0", `is w${i + 1} sure?`][rest % 3];
    cases.push(said);
  }
}
const rule = said => {   // the rule as written, nothing shared with why.js
  const faces = Object.values(said).map(s => (s === "1" || s === "0" ? s : "u"));
  return faces.every(f => f === "1") ? "1" : faces.every(f => f === "0") ? "0" : "u";
};

test("every case of one to five witnesses settles by the rule, never by a vote", () => {
  assert.equal(cases.length, 3 + 9 + 27 + 81 + 243);
  for (const said of cases) {
    const got = answer(["witnesses", said]), want = rule(said);
    assert.equal(got.face, want, JSON.stringify(said));
    const answered = Object.entries(said).filter(([, s]) => s === "1" || s === "0");
    if (want === "u" && answered.length) {
      const who = got.why.find(w => w.includes(" says "));
      assert.ok(who, `a u that someone answered names who said what: ${JSON.stringify(said)}`);
      for (const [name, s] of answered) assert.ok(who.includes(`${name} says ${s}`), `${name} says ${s} in ${who}`);
    }
    if (want !== "u") assert.notEqual(got.face, "u");
  }
});

test("why.js and why.py give every one of those answers byte for byte", () => {
  const formulas = JSON.stringify(cases.map(said => ["witnesses", said]));
  const python = [process.env.U_PYTHON, "python3", "python"].filter(Boolean).find(cmd => {
    try { execFileSync(cmd, ["--version"], { stdio: "ignore" }); return true; } catch { return false; }
  });
  assert.ok(python, "a Python to run why.py is needed for this check");
  const js = execFileSync(process.execPath, ["why-cli.mjs"], { cwd, input: formulas }).toString().trim();
  const py = execFileSync(python, ["why.py"], { cwd, input: formulas }).toString().trim();
  assert.equal(py, js);
});
