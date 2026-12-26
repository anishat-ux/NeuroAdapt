/* NeuroAdapt circuit animation: pure helpers (no drawing, no model equations).
 *
 * Loaded by index.html in the browser and by Node for unit tests (tests/js/test_circuit_core.js).
 * Everything here is display logic: indexing the engine's sampled trajectory, the documented display mapping
 * level = clip((x - lo) / (hi - lo), 0, 1), and which already-computed samples to show between two cursor ticks.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CircuitCore = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  /** Display level of a raw engine value; null/NaN -> null (drawn as "no data"); zero-width range -> 0. */
  function level(x, lo, hi) {
    if (x === null || x === undefined || !Number.isFinite(x)) return null;
    if (!(hi > lo)) return 0;
    const v = (x - lo) / (hi - lo);
    return v < 0 ? 0 : v > 1 ? 1 : v;
  }

  function clampIndex(i, n) {
    if (!Number.isFinite(i) || n <= 0) return 0;
    return Math.max(0, Math.min(n - 1, Math.round(i)));
  }

  /** Samples to show while moving from index `from` to `to`.
   *  Playing forward: every computed sample in (from, to], so motion passes through real samples only.
   *  Otherwise (paused, reset, slider jump, backwards): jump straight to `to`. */
  function tweenSteps(from, to, playing, maxSteps) {
    maxSteps = maxSteps || 400;
    if (!playing || !(to > from) || to - from > maxSteps) return [to];
    const out = [];
    for (let i = from + 1; i <= to; i++) out.push(i);
    return out;
  }

  /** Pulse status at sample i: k = number of pulses started by t_i, on = engine input indicator eps(t_i) == 1. */
  function pulseInfo(payload, i) {
    const t = payload.t[i];
    let k = 0;
    for (const p of payload.pulses) if (t >= p[0]) k += 1;
    return { k: k, n: payload.n_pulses, on: payload.eps[i] === 1 };
  }

  /** Raw values and display levels of one condition at sample i. */
  function frameState(payload, condIndex, i) {
    const c = payload.conditions[condIndex];
    if (!c || !c.ok) return null;
    const raw = {}, lev = {};
    for (const p of payload.props) {
      const series = c.raw[p.var];
      const x = series ? series[i] : null;
      raw[p.var] = x === undefined ? null : x;
      lev[p.id] = level(raw[p.var], p.range[0], p.range[1]);
    }
    return { raw: raw, level: lev };
  }

  /** Validate a payload; returns a list of problems (empty = drawable). */
  function validate(payload) {
    const out = [];
    if (!payload) return ["no payload"];
    if (payload.status !== "ok") return [payload.reason || "payload unavailable"];
    const n = (payload.t || []).length;
    if (n < 2) out.push("time vector missing");
    for (let k = 1; k < n; k++) if (!(payload.t[k] > payload.t[k - 1])) { out.push("time not increasing"); break; }
    if ((payload.eps || []).length !== n) out.push("input indicator length mismatch");
    for (const c of payload.conditions || []) {
      if (!c.ok) continue;
      for (const p of payload.props) {
        const s = c.raw[p.var];
        if (!s || s.length !== n) out.push(c.label + ": " + p.var + " missing or wrong length");
      }
    }
    return out;
  }

  return { level, clampIndex, tweenSteps, pulseInfo, frameState, validate };
});
