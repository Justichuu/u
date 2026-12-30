// Differential fuzz of the two reason ports: one seeded stream of formulas, good and malformed, answered by why.js
// here and by why.py in one child process, compared formula by formula. A refusal must be a refusal in both, and an
// answer must be the same bytes in both. U_FUZZ_SEED and U_FUZZ_N replay or widen a run; a failure prints its seed.
import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { answer } from "../why.js";

const root = fileURLToPath(new URL("..", import.meta.url));
const seed = Number(process.env.U_FUZZ_SEED ?? 20261217), count = Number(process.env.U_FUZZ_N ?? 3000);
const python = [process.env.U_PYTHON, "python3", "python"].find(cmd => {
  try { return cmd && execFileSync(cmd, ["--version"], { stdio: "ignore" }) !== undefined; } catch { return false; }
});

// mulberry32: a small seeded generator, so a failing stream can be replayed exactly.
const rng = s => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32; };
const QUESTIONS = ["1", "0", "u", "r", "s", "is it raining", "", " ", "\t\n", "\u00a0", "\ufeff", "\u001f", "\u0085",
  "\u2028", "é", "日本", "😀", "\ud800", "a\udc00b", "__proto__", "constructor", "toString", "2", "10", "-1", "01", "4294967294", "4294967295", "\u0663"];
const OPS = ["not", "settled", "and", "or", "witnesses", "xor", "constructor", "toString", "__proto__", "hasOwnProperty"];

const formula = (pick, depth) => {
  const r = pick();
  if (depth <= 0 || r < 0.35) return QUESTIONS[Math.floor(pick() * QUESTIONS.length)];
  if (r < 0.40) return [null, 1, true, {}, [], ["not"], [["not"], "1"]][Math.floor(pick() * 7)];   // not a formula
  const op = r < 0.93 ? OPS[Math.floor(pick() * 4)] : OPS[Math.floor(pick() * OPS.length)];
  if (op === "witnesses" || pick() < 0.05) {
    const saidBy = {}, n = Math.floor(pick() * 4);
    for (let i = 0; i < n; i++) saidBy[QUESTIONS[Math.floor(pick() * QUESTIONS.length)] || "w" + i] = formula(pick, depth - 1);
    return [op, pick() < 0.9 ? saidBy : Object.keys(saidBy)];
  }
  const parts = Math.floor(pick() * 4);   // 0 to 3 parts: the right count and the wrong ones
  return [op, ...Array.from({ length: parts }, () => formula(pick, depth - 1))];
};

const heardJs = f => { try { return JSON.stringify(answer(f)); } catch { return "refused"; } };
const DRIVER = `import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("why", sys.argv[1]); why = importlib.util.module_from_spec(spec); spec.loader.exec_module(why)
out = []
for f in json.loads(sys.stdin.buffer.read().decode("utf-8")):
    try: out.append(why.dumps([f])[1:-1])
    except Exception: out.append("refused")
sys.stdout.buffer.write(json.dumps(out).encode("utf-8"))`;

test("why.js and why.py refuse and answer the same fuzzed formulas", { skip: !python && "U: no Python found; set U_PYTHON" }, () => {
  const pick = rng(seed), formulas = Array.from({ length: count }, () => formula(pick, 4));
  const text = JSON.stringify(formulas);
  const py = JSON.parse(execFileSync(python, ["-c", DRIVER, root + "why.py"], { input: text, encoding: "utf8", maxBuffer: 1 << 28 }));
  assert.equal(py.length, count);
  let answered = 0;
  formulas.forEach((f, i) => {
    const js = heardJs(f);
    answered += js !== "refused";
    assert.equal(py[i], js, `seed ${seed}, formula ${i}: ${JSON.stringify(f)}`);
  });
  assert.ok(answered > count / 10 && answered < count, `the stream must hold both answers and refusals (${answered} of ${count} answered)`);
});
