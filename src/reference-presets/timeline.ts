// 秒(ms)ベースの尺 → 整数フレーム。累積時刻を丸めるので境界が連続し、合計が目標尺に一致する。
// fps が変わっても（30/60）同じ秒数になる。依存なしの純粋関数（node --test で検証）。

export const frameBoundaries = (durationsMs: number[], fps: number): number[] => {
  if (!(fps > 0)) throw new Error(`invalid fps: ${fps}`);
  const out = [0];
  let cum = 0;
  for (const d of durationsMs) {
    if (!(d > 0)) throw new Error(`cut duration must be positive: ${d}`);
    cum += d;
    out.push(Math.round((cum * fps) / 1000));
  }
  for (let i = 1; i < out.length; i++) {
    if (out[i] <= out[i - 1]) {
      throw new Error(`cut ${i} is shorter than one frame at ${fps}fps`);
    }
  }
  return out;
};

export type Timed = { start_ms: number; end_ms: number };

export const toFrameTimeline = <T extends Timed>(cuts: T[], fps: number) => {
  for (let i = 1; i < cuts.length; i++) {
    if (cuts[i].start_ms !== cuts[i - 1].end_ms) {
      throw new Error(`gap/overlap between cut ${i} and ${i + 1}`);
    }
  }
  const b = frameBoundaries(
    cuts.map((c) => c.end_ms - c.start_ms),
    fps,
  );
  return {
    totalFrames: b[b.length - 1],
    cuts: cuts.map((c, i) => ({
      ...c,
      from: b[i],
      durationInFrames: b[i + 1] - b[i],
    })),
  };
};

export const msToFrames = (ms: number, fps: number) =>
  Math.max(1, Math.round((ms * fps) / 1000));
