/* Unit tests for app/components/circuit/circuit_core.js (pure display helpers). Run: node tests/js/test_circuit_core.js */
"use strict";
const assert = require("assert");
const path = require("path");
const CC = require(path.join(__dirname, "..", "..", "app", "components", "circuit", "circuit_core.js"));

let n = 0;
function test(name, fn) { fn(); n += 1; }

// level(): documented display mapping, clipped, NaN-safe
test("level maps and clips", () => {
  assert.strictEqual(CC.level(0.3, 0.2, 2.0), (0.3 - 0.2) / 1.8);
  assert.strictEqual(CC.level(-5, 0, 1), 0);
  assert.strictEqual(CC.level(5, 0, 1), 1);
  assert.strictEqual(CC.level(null, 0, 1), null);
  assert.strictEqual(CC.level(NaN, 0, 1), null);
  assert.strictEqual(CC.level(0.5, 1, 1), 0); // zero-width range
});

test("clampIndex stays in range", () => {
  assert.strictEqual(CC.clampIndex(-3, 10), 0);
  assert.strictEqual(CC.clampIndex(99, 10), 9);
  assert.strictEqual(CC.clampIndex(3.6, 10), 4);
  assert.strictEqual(CC.clampIndex(5, 0), 0);
});

// tweenSteps(): play forward -> every intermediate sample; else jump
test("tweenSteps forward vs jump", () => {
  assert.deepStrictEqual(CC.tweenSteps(2, 5, true), [3, 4, 5]);
  assert.deepStrictEqual(CC.tweenSteps(2, 5, false), [5]); // paused: jump
  assert.deepStrictEqual(CC.tweenSteps(5, 2, true), [2]);  // backwards: jump
  assert.deepStrictEqual(CC.tweenSteps(5, 5, true), [5]);  // same
  assert.deepStrictEqual(CC.tweenSteps(0, 9999, true, 400), [9999]); // huge skip: jump, not thousands of steps
});

function payload() {
  return {
    status: "ok", t: [0, 1, 2, 3], eps: [0, 1, 0, 0], pulses: [[1, 1.25]], n_pulses: 1,
    props: [{ id: "n1", var: "N1", range: [0, 1] }, { id: "stress", var: "S", range: [0, 10] }],
    conditions: [
      { key: "ref", label: "Reference", ok: true, raw: { N1: [0.2, 0.9, 0.5, 0.2], S: [0, 2, 5, 1] } },
      { key: "alt", label: "Altered", ok: false, reason: "no baseline" },
    ],
  };
}

test("pulseInfo tracks pulse count and input", () => {
  const p = payload();
  assert.deepStrictEqual(CC.pulseInfo(p, 0), { k: 0, n: 1, on: false });
  assert.deepStrictEqual(CC.pulseInfo(p, 1), { k: 1, n: 1, on: true });
  assert.deepStrictEqual(CC.pulseInfo(p, 2), { k: 1, n: 1, on: false });
});

test("frameState maps raw to levels, null for unavailable condition", () => {
  const p = payload();
  const f = CC.frameState(p, 0, 1);
  assert.strictEqual(f.raw.N1, 0.9);
  assert.strictEqual(f.level.n1, 0.9);
  assert.strictEqual(f.level.stress, 0.2); // 2 / 10
  assert.strictEqual(CC.frameState(p, 1, 1), null);
});

test("validate catches bad payloads", () => {
  assert.deepStrictEqual(CC.validate(payload()), []);
  assert.deepStrictEqual(CC.validate({ status: "unavailable", reason: "x" }), ["x"]);
  const p = payload(); p.t = [0, 0, 2, 3];
  assert.ok(CC.validate(p).includes("time not increasing"));
  const q = payload(); q.conditions[0].raw.N1 = [0.2, 0.9];
  assert.ok(CC.validate(q).some((m) => m.includes("N1")));
  const r = payload(); r.eps = [0, 1];
  assert.ok(CC.validate(r).includes("input indicator length mismatch"));
});

console.log(`circuit_core.js: ${n} tests passed`);
