// src/reference-presets/timeline.ts のテスト: node --experimental-strip-types --test scripts/video_reference/tests/timeline.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { frameBoundaries, toFrameTimeline } from "../../../src/reference-presets/timeline.ts";

const plan = JSON.parse(
  (await import("node:fs")).readFileSync(new URL("../../../src/reference-presets/demo/demo-plan.json", import.meta.url), "utf8"),
);

test("30fps / 60fps で同じ秒数", () => {
  const t30 = toFrameTimeline(plan.cuts, 30);
  const t60 = toFrameTimeline(plan.cuts, 60);
  assert.equal(t30.totalFrames / 30, plan.total_ms / 1000);
  assert.equal(t60.totalFrames / 60, plan.total_ms / 1000);
  assert.equal(t30.totalFrames, plan.total_frames);
});

test("境界が連続し合計が一致", () => {
  const b = frameBoundaries([333, 333, 334, 1234], 30);
  assert.equal(b[b.length - 1], Math.round((2234 * 30) / 1000));
  const t = toFrameTimeline(plan.cuts, 30);
  let cursor = 0;
  for (const c of t.cuts) {
    assert.equal(c.from, cursor);
    assert.ok(c.durationInFrames > 0);
    cursor += c.durationInFrames;
  }
  assert.equal(cursor, t.totalFrames);
});

test("1 フレーム未満のカットと隙間は拒否", () => {
  assert.throws(() => frameBoundaries([10], 30));
  assert.throws(() => toFrameTimeline([{ start_ms: 0, end_ms: 100 }, { start_ms: 101, end_ms: 200 }], 30));
});
