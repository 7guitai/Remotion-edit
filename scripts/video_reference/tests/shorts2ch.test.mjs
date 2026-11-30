// 2ch 風ショートの絵コンテが safe area・カード幅・タイミングの制約を満たすか
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { LAYOUT, cardHeight, lineFits, stackFits } from "../../../src/reference-presets/shorts2ch/layout.ts";
import { frameBoundaries } from "../../../src/reference-presets/timeline.ts";

const sb = JSON.parse(fs.readFileSync(new URL("../../../src/reference-presets/shorts2ch/konjac-short.timed.json", import.meta.url), "utf8"));
const W = sb.width, H = sb.height;

test("合計尺は 60 秒以内・30/60fps で同じ秒数", () => {
  const d = sb.cuts.map((c) => c.duration_ms);
  const total = d.reduce((a, b) => a + b, 0);
  assert.ok(total <= 60000, `${total} ms`);
  assert.equal(frameBoundaries(d, 30).at(-1), Math.round((total * 30) / 1000));
  assert.equal(frameBoundaries(d, 60).at(-1), Math.round((total * 60) / 1000));
});

test("音声はカット内に収まり、重ならない", () => {
  for (const c of sb.cuts) {
    let prevEnd = 0;
    for (const card of [c.top, ...(c.bottom ?? [])]) {
      assert.ok(fs.existsSync(new URL(`../../../public/${card.voice}`, import.meta.url)), `${c.id}: ${card.voice} がない`);
      assert.ok(card.delay_ms >= prevEnd, `${c.id}: 音声が重なる`);
      prevEnd = card.delay_ms + card.voice_ms;
    }
    assert.ok(prevEnd < c.duration_ms, `${c.id}: 音声がカットからはみ出す`);
  }
});

test("素材は 20 点以内（いらすとやの商用利用条件）で、すべて絵コンテに登録済み", () => {
  const used = new Set();
  for (const c of sb.cuts) {
    if (typeof c.visual === "string") continue;
    if (c.visual.bgImage) used.add(c.visual.bgImage);
    for (const it of c.visual.items) if (it.src) used.add(it.src);
  }
  assert.ok(used.size <= 20);
  for (const f of used) assert.ok(sb.illustrations[f], `${f} が illustrations に未登録`);
});

test("上部カードは中央画像枠に重ならない（3 行まで）・幅に収まる", () => {
  for (const c of sb.cuts) {
    const bottom = LAYOUT.topCardTop * H + cardHeight(c.top.text, c.top.fontScale);
    assert.ok(bottom <= LAYOUT.photoTop * H, `${c.id}: top card overlaps photo`);
    assert.ok(lineFits(c.top.text, LAYOUT.photoWidth * W, c.top.fontScale), `${c.id}: top line too long`);
  }
});

test("下部スタックは 3 段以内・下端 15% を空ける・幅に収まる・カット内に出る", () => {
  for (const c of sb.cuts) {
    const items = c.bottom ?? [];
    assert.ok(items.length <= 3, c.id);
    assert.ok(stackFits(items, H), `${c.id}: stack exceeds safe area`);
    for (const it of items) {
      assert.ok(lineFits(it.text, (1 - LAYOUT.stackLeft - LAYOUT.stackRight) * W, it.fontScale), `${c.id}: bottom line too long`);
      assert.ok((it.delay_ms ?? 0) < c.duration_ms - 500, `${c.id}: card appears too late to read`);
    }
  }
});
