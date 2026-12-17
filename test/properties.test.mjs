// Property tests: seeded random inputs against laws each module states in its own comments. U_FUZZ_SEED replays a run.
import test from "node:test";
import assert from "node:assert/strict";
import { createU, canonical, digest, verifyHistory } from "../u.mjs";
import { bytes, split, join } from "../u-byte.js";
import { pack as pack2, unpack as unpack2 } from "../u2.js";
import { toU5, fromU5, unpack as unpack5 } from "../u5.js";
import { six, mirror, not6 } from "../u6.js";
import { known, unknown, not, and, or, settled } from "../why.js";

const seed = Number(process.env.U_FUZZ_SEED ?? 20261217);
const rng = s => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32; };
const one = (pick, list) => list[Math.floor(pick() * list.length)];

test("u-bytes: a cut stream joins back to itself, each byte closes by its rule, split and join are inverse", () => {
  const pick = rng(seed);
  for (let i = 0; i < 2000; i++) {
    const stream = Array.from({ length: Math.floor(pick() * 40) }, () => one(pick, ["1", "0", "u"]));
    for (const by of ["whole", "every"]) {
      const cut = bytes(stream, by);
      assert.equal(cut.bytes.join("") + cut.open, stream.join(""));
      for (const b of cut.bytes) {
        assert.ok(by === "whole" ? [...b].filter(f => f === "u").length === 3 : b.endsWith("uuu"));
        assert.equal(join(split(b)), b);
      }
    }
  }
});

test("U2 and U5 bytes: every value packs and unpacks back; holes and bad digits are refused", () => {
  for (const a of ["1", "0"]) for (const b of ["1", "0"]) for (const c of ["1", "0", "u"]) assert.deepEqual(unpack2(pack2(a, b, c)), [a, b, c]);
  for (let n = 0; n < 243; n++) assert.equal(fromU5(toU5(n)), n);
  for (let n = 243; n < 256; n++) assert.equal(unpack5(n), "u");
  assert.throws(() => fromU5([, , "1", "1", "1"]), TypeError);   // eslint-disable-line no-sparse-arrays
  assert.throws(() => fromU5(["1", "1", "1", "1", "2"]), TypeError);
});

test("U6: mirror and not undo themselves on all six values", () => {
  for (const v of six) { assert.deepEqual(mirror(mirror(v)), v); assert.deepEqual(not6(not6(v)), v); assert.notDeepEqual(mirror(v), v); }
});

test("why: De Morgan holds for faces and kept reasons; settled is never u", () => {
  const pick = rng(seed + 1), QS = ["p", "q", "r"];
  const value = () => (pick() < 0.5 ? known(one(pick, ["1", "0"])) : unknown(one(pick, QS)));
  const grow = d => (d <= 0 || pick() < 0.3 ? value() : one(pick, [() => not(grow(d - 1)), () => and(grow(d - 1), grow(d - 1)), () => or(grow(d - 1), grow(d - 1))])());
  const same = (x, y) => { assert.equal(x.face, y.face); assert.deepEqual([...x.why].sort(), [...y.why].sort()); };
  for (let i = 0; i < 3000; i++) {
    const a = grow(3), b = grow(3);
    same(not(and(a, b)), or(not(a), not(b)));
    same(not(or(a, b)), and(not(a), not(b)));
    same(not(not(a)), a);
    assert.notEqual(settled(a).face, "u");
  }
});

// Random finite JSON, with keys that tempt a sorter or a prototype: "__proto__", integer-like, unicode.
const json = (pick, d) => {
  const r = pick();
  if (d <= 0 || r < 0.4) return one(pick, [null, true, false, 0, -0, 1.5, -1e21, 2 ** 53, "", "u", "é😀", "\u2028"]);
  if (r < 0.7) return Array.from({ length: Math.floor(pick() * 4) }, () => json(pick, d - 1));
  const o = {};
  for (let i = Math.floor(pick() * 4); i > 0; i--) o[one(pick, ["a", "b", "10", "2", "__proto__", "é", "😀", "Z"])] = json(pick, d - 1);
  return JSON.parse(JSON.stringify(o));   // as a receiver would get it: "__proto__" an own key
};
const shuffled = (pick, v) => (Array.isArray(v) ? v.map(x => shuffled(pick, x)) : v && typeof v === "object"
  ? Object.fromEntries(Object.entries(v).sort(() => pick() - 0.5).map(([k, x]) => [k, shuffled(pick, x)])) : v);

test("canonical: key order never changes the text or digest, and the text parses back to the same data", async () => {
  const pick = rng(seed + 2);
  for (let i = 0; i < 1500; i++) {
    const v = json(pick, 4), text = canonical(v);
    assert.equal(canonical(shuffled(pick, v)), text);
    assert.equal(canonical(JSON.parse(text)), text);
    if (i % 50 === 0) assert.equal(await digest(shuffled(pick, v)), await digest(v));
  }
});

test("receipts: changing any one field of any record breaks the chain", async () => {
  const pick = rng(seed + 3), U = await createU({ now: () => 0, wall: () => 0 });
  for (let i = 0; i < 6; i++) await U.send(one(pick, ["text", "nowhere"]), json(pick, 2));
  const history = U.history();
  assert.equal(await verifyHistory(history), true);
  for (let r = 0; r < history.length; r++) for (const key of Object.keys(history[r])) {
    const changed = structuredClone(history);
    changed[r][key] = key === "sequence" ? changed[r][key] + 1 : typeof changed[r][key] === "string" ? changed[r][key] + "x" : "x";
    assert.equal(await verifyHistory(changed), false, `record ${r}, field ${key}`);
  }
  assert.equal(await verifyHistory(history.slice(1)), false);
  assert.equal(await verifyHistory([...history].reverse()), false);
});
