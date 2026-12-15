// The check. Exit 0 all measured and agreeing, 1 a disagreement, 2 nothing
// failed and not everything was looked at. The three-way exit is Codex's and
// it is right: a grey must not leave through the same door as a green.
// Run u.js, u.py and u.sh, read the tape each one produces, and prove they
// agree. That agreement is the whole claim: the fingerprint comes out of what
// the device does, not out of anything written next to it.
//
//   node verify.mjs

import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import { u, not, and, or, tape, KNOWN } from "./u.js";

const KEY = "66cce8d50854";
const cwd = fileURLToPath(new URL('.', import.meta.url));
// Prefer python3 on machines where `python` is absent (common on Linux CI).
// U_PYTHON / U_SHELL still override when set.
function resolveCmd(envName, candidates) {
  if (process.env[envName]) return process.env[envName];
  for (const cmd of candidates) {
    try {
      execFileSync(cmd, ["--version"], { stdio: "ignore" });
      return cmd;
    } catch {}
  }
  return candidates[0];
}
const ports = [
  ["u.js  node", [process.execPath, ["u.js"]]],
  ["u.py  python", [resolveCmd("U_PYTHON", ["python3", "python"]), ["u.py"]]],
  ["u.sh  sh", [resolveCmd("U_SHELL", ["sh"]), ["u.sh"]]],
];

let bad = 0, grey = 0;
const say = (face, name, detail) => {
  if (face === "0") bad++;
  if (face === "u") grey++;
  console.log(`  ${face}  ${name}${detail ? "  " + detail : ""}`);
};

console.log("\nthe tape, once per runtime\n");
for (const [name, [cmd, args]] of ports) {
  let got;
  try {
    const out = execFileSync(cmd, args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
    got = (out.match(/tape\s+(\S+)/) || [])[1];
  } catch (err) {
    // A runtime that is not installed is u, not 0. It was not measured here,
    // and it is counted as not measured rather than quietly skipped. A grey
    // that does not reach the last line is the same lie as a false green.
    if (err.code === 'ENOENT') say("u", name, "runtime not found; provide its path with U_PYTHON or U_SHELL and rerun");
    else say("0", name, `runtime failed: ${err.code || 'exit ' + err.status}`);
    continue;
  }
  say(got === KNOWN ? "1" : "0", name, got);
}

const tapeGrey = grey;   // the runtimes measured are counted from the tape ports alone

// Reasons travel the same in both ports (why.js, why.py): one list of formulas to each, their answers compared byte
// for byte. Two levels of not, settled, and and or over two questions and 1 and 0, and three witnesses over each.
console.log("\nreasons, once per port\n");
const atoms = ["r", "s", "1", "0"];
const grow = ps => [...ps.flatMap(p => [["not", p], ["settled", p]]), ...ps.flatMap(a => ps.flatMap(b => [["and", a, b], ["or", a, b]]))];
const level1 = [...atoms, ...grow(atoms)];
const formulas = [...level1, ...grow(level1), ...atoms.flatMap(a => atoms.flatMap(b => atoms.map(c => ["witnesses", { first: a, second: b, third: c }])))];
const heard = [];
for (const [name, [cmd, args]] of [["why.js  node", [process.execPath, ["why-cli.mjs"]]], ["why.py  python", [ports[1][1][0], ["why.py"]]]]) {
  try {
    heard.push(execFileSync(cmd, args, { cwd, input: JSON.stringify(formulas), encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] }).trim());
  } catch (err) {
    if (err.code === 'ENOENT') say("u", name, "runtime not found; provide its path with U_PYTHON and rerun");
    else say("0", name, `runtime failed: ${err.code || 'exit ' + err.status}`);
  }
}
if (heard.length === 2) say(heard[0] === heard[1] ? "1" : "0", "why.js and why.py give the same answers", `${formulas.length} formulas`);

console.log("\nwhat the tape has to be\n");
say(tape() === KNOWN ? "1" : "0", "tape is the published 22 characters", KNOWN);
say(createHash("sha256").update(KNOWN).digest("hex").slice(0, 12) === KEY ? "1" : "0", "key is the hash of the tape", KEY);

console.log("\nthe two rules the tape is watching\n");
let refused = false;
try { u(); } catch { refused = true; }
say(refused ? "1" : "0", "a bare u is refused", "stone 4");
say(or("u", not("u")) === "u" && and("u", not("u")) === "u" ? "1" : "0",
    "all is and isn't all", "or(u, not u) and and(u, not u) are both u");

// The last line never rounds a grey up. "Nothing failed" and "everything was
// looked at" are different results, and a reader who only reads this line is
// entitled to both.
const runtimes = ports.length, measured = runtimes - tapeGrey;
const coverage = `${measured} of ${runtimes} runtimes measured` + (tapeGrey ? `, ${tapeGrey} u` : "");
if (bad) console.log(`\n0  ${bad} failed. ${coverage}\n`);
else if (grey) console.log(`\nu  nothing failed, and not everything was looked at. ${coverage}\n`);
else console.log(`\n1  the listed runtimes agree on this finite table. ${coverage}\n`);
process.exit(bad ? 1 : grey ? 2 : 0);
