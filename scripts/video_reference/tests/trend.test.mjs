// 流行型ショート（tkg-short）の絵コンテ検査: 文字サイズ・safe area・音声・素材
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { BOX, fitCard, fitStack } from "../../../src/reference-presets/trend/layout.ts";
import { frameBoundaries } from "../../../src/reference-presets/timeline.ts";

const sb = JSON.parse(fs.readFileSync(new URL("../../../src/reference-presets/trend/tkg-short.timed.json", import.meta.url), "utf8"));

test("60 秒以内・30/60fps で同じ秒数", () => {
  const d = sb.cuts.map((c) => c.duration_ms);
  const total = d.reduce((a, b) => a + b, 0);
  assert.ok(total <= 60000, `${total} ms`);
  assert.equal(frameBoundaries(d, 60).at(-1), Math.round((total * 60) / 1000));
});

test("上段カードは大きな文字で収まり、画面上端に食い込まない", () => {
  for (const c of sb.cuts) {
    const f = fitCard(c.top.text, BOX.top.w, BOX.top.maxH, BOX.top.maxSize, BOX.top.minSize);
    assert.ok(f.fits, `${c.id}: 収まらない`);
    assert.ok(f.fontSize >= 70, `${c.id}: 文字が小さすぎる (${f.fontSize}px)`);
    assert.ok(BOX.top.bottomY - f.height >= BOX.top.minY, `${c.id}: 上にはみ出す`);
  }
});

test("下段は 3 段以内・下端 15% を空ける・読める大きさ", () => {
  for (const c of sb.cuts) {
    const items = c.bottom ?? [];
    if (!items.length) continue;
    assert.ok(items.length <= 3);
    const s = fitStack(items.map((i) => i.text), items.length === 1 ? (items[0].fontScale ?? 1) : 1);
    assert.ok(s.fits, `${c.id}: 収まらない`);
    assert.ok(BOX.bottom.y + s.total <= 1920 * 0.85, `${c.id}: safe area を超える`);
    assert.ok(s.fontSize >= 60, `${c.id}: 文字が小さすぎる (${s.fontSize}px)`);
  }
});

test("音声はカード表示と同時に始まり、重ならず、カット内に収まる", () => {
  for (const c of sb.cuts) {
    let prevEnd = 0;
    for (const card of [c.top, ...(c.bottom ?? [])]) {
      assert.ok(fs.existsSync(new URL(`../../../public/${card.voice}`, import.meta.url)), `${card.voice} がない`);
      assert.ok(card.delay_ms >= prevEnd);
      prevEnd = card.delay_ms + card.voice_ms;
    }
    assert.ok(prevEnd < c.duration_ms);
  }
});

test("写真はすべて出典（ページ URL）付きで登録されている", () => {
  for (const c of sb.cuts) {
    const a = sb.illustrations[c.photo.src];
    assert.ok(a && a.page && a.site, `${c.photo.src}`);
  }
});
