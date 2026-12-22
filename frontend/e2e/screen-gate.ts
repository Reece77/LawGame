// PT-M30c fix (2026-12-21): the screens' speed gate, relative to the runner, as PT-M23a made
// T12's (`tests/balance/test_pt_m5.py` `t12_gate`). CI's shared runners vary about twofold and
// every screen moves with them, so a screen near the limit failed on a slow runner while the
// game was unchanged (Market 1,025 ms on PR #74's run). The reference screen, timed in the same
// run, keeps the absolute limit. Every other screen's reading over the reference's is at most
// the limit over the reference's reading on the reference machine: each screen may take what
// the limit is on the reference machine, scaled by how fast this runner read the reference.

export type Reading = [screen: string, ms: number];

export type Gate = {
  /** The screen whose reading keeps the absolute limit. */
  reference: string;
  /** The limit, in ms: the reference's on any runner, every screen's on the reference machine. */
  limitMs: number;
  /** The reference's reading on the reference machine, in ms. */
  referenceLocalMs: number;
};

/** Every screen's cap on its reading over the reference's. */
export function ratioCap(gate: Gate): number {
  return gate.limitMs / gate.referenceLocalMs;
}

/** One line per reading (its ms, its ratio to the reference and the cap) and the failures. */
export function gateScreens(times: Reading[], gate: Gate): { lines: string[]; failures: string[] } {
  const ref = times.find(([s]) => s === gate.reference);
  if (ref === undefined) {
    return { lines: [], failures: [`the reference ${gate.reference} was not timed`] };
  }
  const refMs = Math.max(ref[1], 1);
  const cap = ratioCap(gate);
  const lines: string[] = [];
  const failures: string[] = [];
  for (const [screen, ms] of times) {
    if (screen === gate.reference) {
      lines.push(
        `${screen.padEnd(16)} ${String(ms).padStart(5)} ms  reference (limit ${gate.limitMs} ms)`,
      );
      if (ms > gate.limitMs) {
        failures.push(`${screen} (reference) ${ms} ms over ${gate.limitMs} ms`);
      }
      continue;
    }
    const ratio = ms / refMs;
    lines.push(
      `${screen.padEnd(16)} ${String(ms).padStart(5)} ms  ratio ${ratio.toFixed(2)} (cap ${cap.toFixed(2)})`,
    );
    if (ratio > cap) {
      failures.push(
        `${screen} ${ms} ms: ratio ${ratio.toFixed(2)} to ${gate.reference}'s ${ref[1]} ms, over the cap ${cap.toFixed(2)}`,
      );
    }
  }
  return { lines, failures };
}
