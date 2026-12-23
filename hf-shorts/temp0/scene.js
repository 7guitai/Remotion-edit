/* draw(t): 時刻 t 秒の1コマを canvas に描く。前のコマに依存しない。
   声の時刻は timing.json、言葉は script.json（build.py が data.js にまとめる）。 */
const W = 1080, H = 1920, L = DATA.script.lines, TM = DATA.timing.lines, TOTAL = DATA.timing.total;
const C = { bg: "#0A0E17", panel: "#131A28", line: "#2B3650", fg: "#F3F6FC", dim: "#8C99B3", amber: "#FFB72B", cyan: "#3FD0FF", red: "#FF4D4D", green: "#3DDC97" };
const SANS = '"Noto Sans JP"', MONO = '"JetBrains Mono","Noto Sans JP"';
const s = (i) => TM[i].start, p = (i, j) => TM[i].start + TM[i].pauses[j];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lin = (t, a, b, x = 0, y = 1) => x + (y - x) * clamp((t - a) / (b - a));
const ease = (t, a, b, x = 0, y = 1) => { const k = clamp((t - a) / (b - a)); return x + (y - x) * (1 - (1 - k) ** 3); };
const pop = (t, a) => { const d = t - a; return d <= 0 ? 0 : 1 - Math.exp(-d * 13) * Math.cos(d * 15); };
let g, img = {};

function rr(x, y, w, h, r, fill, stroke, lw = 3) {
  g.beginPath(); g.roundRect(x, y, w, h, r);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
}
function T(str, x, y, size, color = C.fg, o = {}) {
  g.font = `${o.w || 900} ${size}px ${o.mono ? MONO : SANS}`;
  g.textAlign = o.align || "left"; g.textBaseline = "alphabetic"; g.fillStyle = color;
  g.fillText(str, x, y);
  return g.measureText(str).width;
}
/** 中心 (x,y) を軸に拡大・回転・薄くして描く */
function at(x, y, k, fn, rot = 0, a = 1) {
  if (k <= 0.001 || a <= 0.001) return;
  g.save(); g.globalAlpha *= clamp(a); g.translate(x, y); g.rotate(rot); g.scale(k, k); fn(); g.restore();
}
function arrow(x1, y1, x2, y2, color, k = 1, lw = 7) {
  if (k <= 0) return;
  const x = x1 + (x2 - x1) * k, y = y1 + (y2 - y1) * k, a = Math.atan2(y2 - y1, x2 - x1);
  g.strokeStyle = color; g.lineWidth = lw; g.lineCap = "round"; g.lineJoin = "round";
  g.beginPath(); g.moveTo(x1, y1); g.lineTo(x, y);
  g.moveTo(x - 20 * Math.cos(a - 0.6), y - 20 * Math.sin(a - 0.6)); g.lineTo(x, y); g.lineTo(x - 20 * Math.cos(a + 0.6), y - 20 * Math.sin(a + 0.6)); g.stroke();
}
function badge(str, x, y, size, bg, fg = C.bg) {
  g.font = `900 ${size}px ${SANS}`; const w = g.measureText(str).width + size * 0.9;
  rr(-w / 2 + x, y - size * 0.82, w, size * 1.64, 14, bg); T(str, x, y + size * 0.36, size, fg, { align: "center" });
}
const src = (str) => T(str, 976, 800, 23, C.dim, { align: "right", w: 700 });
const rand = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/* ===== 場面。舞台は横1000×縦820 ===== */
// 0: 同じ質問・温度0なのに、違う答え
function hook(t) {
  const split = 1.7, bad = p(0, 2) - 0.05;
  T("temperature", 48, 96, 50, C.dim, { mono: 1, w: 700 }); T("= 0", 400, 100, 78, C.amber, { mono: 1, w: 800 });
  T("同じ質問", 952, 92, 40, C.fg, { align: "right" });
  [0, 1].forEach((k) => {
    const y = 140 + k * 300, col = k ? C.cyan : C.amber, d = ease(t, split, split + 0.25);
    rr(40, y, 920, 270, 20, "#0D1320", d > 0 ? col : C.line, 3 + 3 * d);
    T(`${k + 1}回目の答え`, 72, y + 52, 32, C.dim);
    const a = "Feynman was born on May", b = "11, 1918, in ";
    const n = Math.floor(lin(t, 0, split - 0.1, 12, a.length + b.length));
    T(a.slice(0, n), 72, y + 124, 46, C.fg, { mono: 1, w: 700 });
    const w = T(b.slice(0, Math.max(0, n - a.length)), 72, y + 194, 46, C.fg, { mono: 1, w: 700 });
    if (d > 0) at(72 + w + 6, y + 194, 0.7 + 0.3 * pop(t, split), () => T(k ? "New York City" : "Queens, …", 0, 0, 52, col, { mono: 1, w: 800 }));
    else if (t % 0.5 < 0.28) rr(72 + w, y + 156, 22, 46, 2, C.fg);
  });
  at(500, 762, pop(t, bad), () => badge("「毎回同じ」は間違い", 0, 0, 50, C.red, "#fff"));
}
// 1: 温度 T を 1→0 にすると、1位の単語だけが残る（softmax を実際に計算）
const LOGIT = [2.0, 1.55, 1.0, 0.4], WORD = ["単語 A", "単語 B", "単語 C", "単語 D"];
function softmax(temp) { const e = LOGIT.map((z) => Math.exp((z - 2) / temp)), S = e.reduce((a, b) => a + b); return e.map((x) => x / S); }
function argmax(t) {
  const Tm = lin(t, s(1) + 0.9, s(1) + 2.6, 1, 0.02), P = softmax(Tm);
  T("P(単語)", 48, 92, 46, C.fg, { mono: 1, w: 700 }); T("∝ exp( z / T )", 262, 92, 46, C.dim, { mono: 1, w: 700 });
  T("T =", 700, 92, 46, C.fg, { mono: 1, w: 700 }); T(Tm < 0.03 ? "0" : Tm.toFixed(1), 810, 96, 74, C.amber, { mono: 1, w: 800 });
  P.forEach((v, i) => {
    const y = 160 + i * 118, on = i === 0;
    T(WORD[i], 48, y + 58, 42, on ? C.fg : C.dim);
    rr(230, y + 10, 560, 68, 10, "#0D1320"); if (v > 0.004) rr(230, y + 10, 560 * v, 68, 10, on ? C.amber : "#4A5A7E");
    T(`${Math.round(v * 100)}%`, 952, y + 62, 48, on ? C.amber : C.dim, { mono: 1, w: 800, align: "right" });
  });
  at(500, 712, pop(t, p(1, 1)), () => badge("ランダム要素はゼロ …のはず", 0, 0, 52, C.fg));
}
// 2〜3: 1000回 → 80通り。最多の1種類は78回（公表値）、残り79種類への割り振りは作図用
const KIND = (() => { const a = []; for (let i = 0; i < 1000; i++) a.push(i < 78 ? 0 : i < 157 ? i - 77 : 1 + Math.floor(rand(i) ** 1.6 * 79)); for (let i = 999; i > 0; i--) { const j = Math.floor(rand(i + 5000) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; })();
const HUE = (k) => (k === 0 ? C.amber : `hsl(${(k * 137.5) % 360} 72% ${52 + (k % 4) * 7}%)`);
function thousand(t) {
  const n = lin(t, s(2) + 0.1, p(2, 1) - 0.1, 0, 1000), c0 = p(2, 1), num = p(2, 2);
  for (let i = 0; i < Math.floor(n); i++) {
    const c = i % 40, r = Math.floor(i / 40), k = lin(t, c0 + c * 0.02, c0 + 0.2 + c * 0.02);
    g.fillStyle = k < 0.5 ? "#4A5A7E" : HUE(KIND[i]); const q = 17 + 6 * Math.sin(Math.PI * k);
    g.fillRect(44 + c * 23 + (17 - q) / 2, 210 + r * 22.4 + (17 - q) / 2, q, q);
  }
  T("温度0", 48, 92, 46, C.dim); T("で同じ質問を", 176, 92, 46, C.fg);
  T(`${Math.floor(n)}回`, 952, 104, 84, C.fg, { align: "right" });
  T("色＝答えの種類", 48, 168, 34, C.dim);
  const k = pop(t, num);
  if (k > 0) { g.fillStyle = `rgba(10,14,23,${0.62 * clamp(k)})`; g.fillRect(0, 195, 1000, 590); at(500, 510, 1.7 - 0.7 * k, () => { T("80通り", 0, 70, 210, C.amber, { align: "center" }); }, 0, k); }
  src("Thinking Machines Lab 2025 ／ Qwen3-235B");
}
// 4〜5: 103トークン目の分岐
function branch(t) {
  const n = Math.floor(lin(t, s(4), p(4, 1), 0, 102)), sp = p(4, 1) + 0.5, a = p(4, 2) - 0.1, b = p(4, 3) - 0.05;
  for (let i = 0; i < 102; i++) { const c = i % 34, r = Math.floor(i / 34); rr(44 + c * 27, 130 + r * 40, 21, 30, 4, i < n ? C.green : "#1E2840"); }
  T(n < 102 ? `${n}トークン目` : "102トークン目まで", 48, 88, 50, C.fg);
  if (n >= 102) at(850, 70, pop(t, p(4, 1)), () => badge("全部同じ", 0, 0, 42, C.green));
  T("… May 11, 1918, in", 500, 322, 44, C.fg, { mono: 1, w: 700, align: "center" });
  const k = ease(t, sp, sp + 0.5);
  if (k > 0) {
    at(500, 392, pop(t, sp), () => badge("103", 0, 0, 44, C.fg));
    [[260, C.amber, 26], [740, C.cyan, 6]].forEach(([x, col, lw]) => { g.strokeStyle = col; g.lineWidth = lw; g.lineCap = "round"; g.beginPath(); g.moveTo(500 + (x - 500) * 0.12, 440); g.bezierCurveTo(500, 500, x, 450, x + (500 - x) * (1 - k), 440 + 75 * k); g.stroke(); });
  }
  [[260, a, C.amber, "Queens", "992回"], [740, b, C.cyan, "New York City", "8回"]].forEach(([x, w, col, word, cnt]) => at(x, 620, pop(t, w), () => {
    rr(-222, -86, 444, 226, 20, "#0D1320", col, 5); T(word, 0, -22, 44, C.fg, { mono: 1, w: 800, align: "center" }); T(cnt, 0, 102, 104, col, { align: "center" });
  }));
  src("Thinking Machines Lab 2025 ／ Qwen3-235B");
}
// 6: 小数の足し算
function order(t) {
  const a = p(6, 0) + 0.1, b = p(6, 1);
  T("同じ3つの数を足す", 48, 92, 50, C.fg);
  [["(0.1 + 1e20) - 1e20", String((0.1 + 1e20) - 1e20), C.red, a], ["0.1 + (1e20 - 1e20)", String(0.1 + (1e20 - 1e20)), C.green, a + 0.55]].forEach(([e, r, col, w], i) => at(500, 270 + i * 260, pop(t, w), () => {
    rr(-460, -110, 920, 220, 20, "#0D1320", C.line); T(e, -424, -24, 58, C.fg, { mono: 1, w: 700 });
    const k = pop(t, w + 0.35); T("=", -424, 76, 58, C.dim, { mono: 1, w: 700 }); if (k > 0) at(-360, 80, k, () => T(r, 0, 0, 88, col, { mono: 1, w: 800 }));
  }));
  at(500, 735, pop(t, b), () => badge("足す順番で、答えが変わる", 0, 0, 52, C.amber));
}
// 7: 倍精度で残るのは約16桁
function digits(t) {
  const cut = s(7) + 0.9, drop = p(7, 1) + 0.25, dg = "100000000000000000000", cw = 39;
  T("1e20 + 0.1", 48, 100, 66, C.fg, { mono: 1, w: 800 });
  const k = ease(t, cut, cut + 0.4);
  if (k > 0) { rr(30, 236, 16 * cw * k + 8, 112, 12, "rgba(61,220,151,.16)", C.green, 5); T("残るのは約16桁", 38, 212, 42, C.green); }
  [...dg].forEach((d, i) => T(d, 34 + i * cw + cw / 2, 318, 62, i < 16 ? C.fg : k > 0 ? "#5B6885" : C.fg, { mono: 1, w: 800, align: "center" }));
  const f = Math.max(0, t - drop), fall = f * f * 900;
  T("+", 48, 470, 62, C.dim, { mono: 1, w: 800 });
  at(34 + 21.7 * cw, 450 + fall, 1 + 0.25 * pop(t, p(7, 0)), () => T("0.1", 0, 20, 62, C.red, { mono: 1, w: 800, align: "center" }), f * 2.2, 1 - f * 1.2);
  if (t > drop + 0.4) at(500, 640, pop(t, drop + 0.4), () => { T("0.1 は消える", 0, 30, 110, C.red, { align: "center" }); });
}
function gpu(x, y, w, h, label = "GPU") {
  for (let i = 0; i < 6; i++) { g.fillStyle = "#3A4868"; g.fillRect(x + 24 + i * ((w - 66) / 5), y - 16, 18, h + 32); }
  rr(x, y, w, h, 18, "#1B2640", C.dim, 5); if (label) T(label, x + w / 2, y + h / 2 + 18, 50, C.fg, { align: "center", mono: 1, w: 800 });
}
// 8: 同じ計算なら同じ
function same(t) {
  T("同じ計算を、同じGPUで", 48, 92, 50, C.fg);
  [0, 1].forEach((i) => {
    const y = 180 + i * 230, w = s(8) + 0.6 + i * 0.5, k = pop(t, w);
    at(140, y + 80, k, () => { rr(-100, -52, 200, 104, 16, "#0D1320", C.line); T("計算", 0, 18, 48, C.fg, { align: "center" }); });
    arrow(260, y + 80, 350, y + 80, C.dim, lin(t, w + 0.1, w + 0.3)); at(500, y + 80, k, () => gpu(-125, -66, 250, 132)); arrow(650, y + 80, 740, y + 80, C.dim, lin(t, w + 0.3, w + 0.5));
    at(852, y + 80, pop(t, w + 0.5), () => { rr(-100, -52, 200, 104, 16, "#0D1320", C.green, 5); T("58.99", 0, 18, 50, C.green, { align: "center", mono: 1, w: 800 }); });
  });
  at(500, 725, pop(t, p(8, 1)), () => badge("毎回、同じ値になる", 0, 0, 52, C.green));
}
// 9: バッチ
function batch(t) {
  T("サーバーの中では…", 48, 92, 50, C.fg);
  const y0 = 470, k = p(9, 1);
  gpu(90, 640, 820, 110, "GPU");
  rr(90, y0 - 54, 820, 150, 20, "rgba(255,183,43,.07)", t > p(9, 3) - 0.1 ? C.amber : C.line, 5);
  for (let i = 0; i < 8; i++) {
    const me = i === 3, w = me ? s(9) + 0.7 : k + 0.1 + (i > 3 ? i - 1 : i) * 0.13, e = ease(t, w, w + 0.45); if (t < w) continue;
    const x = 146 + i * 101; g.globalAlpha = clamp((t - w) * 6);
    rr(x - 42, 150 + (y0 - 160) * e, 84, 116, 12, me ? C.amber : "#40507A"); T(me ? "あなた" : "他人", x, 150 + (y0 - 160) * e + 69, me ? 26 : 32, me ? C.bg : C.fg, { align: "center" }); g.globalAlpha = 1;
  }
  arrow(500, 578, 500, 612, C.dim, lin(t, p(9, 2) - 0.2, p(9, 2)));
  at(500, 300, pop(t, p(9, 3) - 0.05), () => T("これがバッチ", 0, 30, 116, C.amber, { align: "center" }), 0, 1);
}
// 10: 束の大きさで足す順番が変わる。値は float32 で実際に計算
const F = Math.fround, V = [7.85, 7.11, 29.87, 14.16].map(F);
const SEQ = F(F(F(V[0] + V[1]) + V[2]) + V[3]), PAIR = F(F(V[0] + V[1]) + F(V[2] + V[3]));
const f32 = (x) => { for (let n = 6; n < 10; n++) if (F(+x.toPrecision(n)) === x) return String(+x.toPrecision(n)); };
function tree(t) {
  const start = s(10), swap = p(10, 0);
  [["すいてる時", 1, C.cyan, start + 0.1, 0], ["混んでる時", 8, C.amber, start + 0.5, 500]].forEach(([name, n, col, w, x0], i) => {
    g.save(); g.translate(x0, 0);
    at(250, 60, pop(t, w), () => T(name, 0, 20, 50, col, { align: "center" }));
    for (let j = 0; j < n; j++) at(n === 1 ? 250 : 82 + j * 48, 148, pop(t, w + 0.15 + j * 0.05), () => rr(-19, -26, 38, 52, 7, j === (n === 1 ? 0 : 3) ? C.amber : "#40507A"));
    const L0 = 280, xs = [80, 194, 306, 420], ww = swap + i * 0.25, k = lin(t, ww, ww + 0.7);
    const seg = (a, b, c, d, q) => { const e = clamp(k * 3 - q); if (e > 0) { g.strokeStyle = col; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.moveTo(a, b); g.lineTo(a + (c - a) * e, b + (d - b) * e); g.stroke(); } };
    const plus = (x, y, q) => at(x, y, k * 3 >= q + 1 ? 1 : 0, () => { g.beginPath(); g.arc(0, 0, 25, 0, 7); g.fillStyle = col; g.fill(); T("+", 0, 16, 46, C.bg, { align: "center", mono: 1, w: 800 }); });
    const y1 = 395, y2 = 480, y3 = 565;
    if (i === 0) { seg(80, L0 + 30, 137, y1, 0); seg(194, L0 + 30, 137, y1, 0); seg(137, y1, 210, y2, 1); seg(306, L0 + 30, 210, y2, 1); seg(210, y2, 250, y3, 2); seg(420, L0 + 30, 250, y3, 2); plus(137, y1, 0); plus(210, y2, 1); plus(250, y3, 2); }
    else { seg(80, L0 + 30, 137, y1, 0); seg(194, L0 + 30, 137, y1, 0); seg(306, L0 + 30, 363, y1, 0); seg(420, L0 + 30, 363, y1, 0); seg(137, y1, 250, y3, 1.4); seg(363, y1, 250, y3, 1.4); plus(137, y1, 0); plus(363, y1, 0); plus(250, y3, 2); }
    xs.forEach((x, j) => at(x, L0, pop(t, w + 0.5 + j * 0.06), () => { rr(-54, -32, 108, 64, 12, "#0D1320", C.line); T(V[j].toFixed(2), 0, 12, 32, C.fg, { mono: 1, w: 700, align: "center" }); }));
    at(250, 675, pop(t, ww + 0.75), () => { rr(-215, -52, 430, 100, 16, "#0D1320", col, 5); T(f32(i ? PAIR : SEQ), 0, 20, 58, col, { mono: 1, w: 800, align: "center" }); });
    g.restore();
  });
  g.strokeStyle = C.line; g.lineWidth = 3; g.beginPath(); g.moveTo(500, 30); g.lineTo(500, 740); g.stroke();
  src("値は32ビット小数で実際に計算（順番の図は簡略化）");
}
// 11: 同点の2語が入れ替わる
function flip(t) {
  const sw = p(11, 0) + 0.1, k = ease(t, sw, sw + 0.35);
  T("次の単語のスコア", 48, 92, 50, C.fg);
  const rows = [["Queens", C.amber, k, k > 0.5 ? "21.4061" : "21.4063"], ["New York City", C.cyan, 1 - k, "21.4062"]];
  rows.forEach(([name, col, pos, val]) => {
    const y = 160 + pos * 230, first = pos < 0.5;
    rr(40, y, 920, 200, 20, "#0D1320", first ? col : C.line, first ? 7 : 3);
    T(first ? "1位" : "2位", 74, y + 122, 60, first ? col : C.dim); T(name, 220, y + 78, 46, C.fg, { mono: 1, w: 700 });
    T(val.slice(0, -1), 220, y + 162, 70, C.fg, { mono: 1, w: 800 }); g.font = `800 70px ${MONO}`; T(val.slice(-1), 220 + g.measureText(val.slice(0, -1)).width, y + 162, 70, C.red, { mono: 1, w: 800 });
  });
  at(500, 700, pop(t, sw + 0.3), () => badge("ここから先は、別の文章", 0, 0, 54, C.red, "#fff"));
  src("スコアの値は説明用の例");
}
// 12: 直すと一致、代わりに遅い
function fix(t) {
  const ok = p(12, 0), slow = p(12, 1);
  T("順番を固定した計算", 48, 92, 50, C.fg);
  for (let i = 0; i < 1000; i++) {
    const c = i % 50, r = Math.floor(i / 50), k = lin(t, ok - 0.1 + c * 0.012, ok + 0.05 + c * 0.012);
    g.fillStyle = k < 0.5 ? HUE(KIND[i]) : C.green; g.fillRect(48 + c * 18.2, 130 + r * 15, 14, 11);
  }
  at(500, 280, pop(t, ok + 0.55), () => badge("1000回すべて一致", 0, 0, 72, C.green));
  [["通常", 26, C.dim, slow], ["順番を固定", 42, C.red, p(12, 2) - 0.1]].forEach(([n, v, col, w], i) => {
    const y = 480 + i * 140, e = ease(t, w, w + 0.6); if (t < w) return;
    T(n, 48, y + 62, 40, C.fg); rr(280, y + 8, 500 * (v / 42) * e, 80, 12, col); T(`${Math.round(v * e)}秒`, 300 + 500 * (v / 42) * e, y + 72, 66, col === C.dim ? C.fg : col);
  });
  if (t > slow) src("一致: Qwen3-235B ／ 時間: Qwen3-8B、GPU1枚で1000件");
}
// 13: まとめ
function sum(t) {
  const a = s(13), b = p(13, 0);
  const up = ease(t, b - 0.35, b - 0.05);
  at(500, 390 - 290 * up, pop(t, a) * (1.9 - 0.9 * up), () => { T("犯人は 乱数", 0, 24, 76, C.dim, { align: "center" }); const k = ease(t, a + 0.7, a + 1); if (k > 0) { g.strokeStyle = C.red; g.lineWidth = 14; g.lineCap = "round"; g.beginPath(); g.moveTo(40, -4); g.lineTo(40 + 162 * k, -4); g.stroke(); } });
  const st = [["サーバーの混み具合", C.amber], ["バッチの大きさ", C.fg], ["足し算の順番", C.fg], ["1位の単語", C.cyan]];
  st.forEach(([n, col], i) => {
    const y = 236 + i * 156, w = b - 0.05 + i * 0.22;
    at(500, y, pop(t, w), () => { rr(-330, -52, 660, 104, 18, i ? "#0D1320" : C.amber, col, 5); T(n, 0, 19, i ? 54 : 60, i ? col : C.bg, { align: "center" }); });
    if (i < 3) arrow(500, y + 62, 500, y + 96, C.dim, lin(t, w + 0.12, w + 0.24));
  });
}
const CUTS = [[0, hook], [s(1), argmax], [s(2), thousand], [s(4), branch], [s(6), order], [s(7), digits], [s(8), same], [s(9), batch], [s(10), tree], [s(11), flip], [s(12), fix], [s(13), sum]];

/* ===== 枠・字幕・立ち絵 ===== */
const SEG = new Intl.Segmenter("ja", { granularity: "word" });
/** 句読点を優先し、単語の途中では折らない */
function wrap(text, size, max) {
  g.font = `900 ${size}px ${SANS}`;
  const units = []; for (const { segment: w } of SEG.segment(text)) { if (units.length && (/[ァ-ヶー0-9]$/.test(units[units.length - 1]) && /^[ァ-ヶー]/.test(w) || /^([ぁ-ん]{1,3}|[、。？！]|目[ぁ-ん]?|%|回|秒)$/.test(w))) units[units.length - 1] += w; else units.push(w); }
  const total = g.measureText(text).width, rows = Math.ceil(total / max - 0.02), out = [];
  let cur = "", goal = total / rows;
  units.forEach((u, i) => {
    const w = g.measureText(cur).width, w2 = g.measureText(cur + u).width;
    if (cur && (w2 > max || (out.length < rows - 1 && (/[、。？]$/.test(cur) ? w > goal * 0.72 : w2 > goal * 1.12)))) { out.push(cur); cur = ""; }
    cur += u;
  });
  if (cur) out.push(cur);
  return out;
}
function caption(i, t) {
  const l = L[i], d = t - TM[i].start, size = 52, col = l.who === "z" ? C.green : "#FF8CC6";
  const rows = wrap(l.text, size, 900), n = i === 0 ? 999 : Math.ceil(lin(d, 0, TM[i].dur * 0.82, 0, l.text.length));
  const hit = new Set(); l.mark.forEach((m) => { const a = l.text.indexOf(m); for (let k = 0; a >= 0 && k < m.length; k++) hit.add(a + k); });
  rr(40, 1222, 9, rows.length * 70 + 4, 5, col);
  let c = 0;
  rows.forEach((r, ri) => { let x = 72; for (const ch of r) { if (c < n) T(ch, x, 1274 + ri * 70, size, hit.has(c) ? C.amber : C.fg); g.font = `900 ${size}px ${SANS}`; x += g.measureText(ch).width; c++; } });
}
function chara(who, cur, t) {
  const talk = L[cur].who === who; let k = cur; while (k >= 0 && L[k].who !== who) k--;
  const d = t - TM[cur].start, open = talk && TM[cur].mouth.some(([a, b]) => d >= a - 0.02 && d < a + (b - a) * 0.72);
  const im = img[`${who}_${k >= 0 ? L[k].face : "normal"}${open ? "_talk" : ""}`], h = who === "z" ? 640 : 660, w = (h * im.width) / im.height;
  const hop = talk && d < 0.4 ? Math.sin((d / 0.4) * Math.PI) * 22 : 0;
  g.save(); g.globalAlpha = talk ? 1 : 0.5; g.translate(who === "z" ? 720 : 250, 1470 + h - hop); g.rotate(Math.sin(t * 2.1 + (who === "z" ? 0 : 1.7)) * 0.014); const z = talk ? 1 : 0.95; g.scale(z, z);
  g.drawImage(im, -w / 2, -h, w, h); g.restore();
}
function draw(t) {
  let cur = 0; while (cur < L.length - 1 && t >= s(cur + 1) - 0.03) cur++;
  let k = 0; while (k < CUTS.length - 1 && t >= CUTS[k + 1][0] - 0.02) k++;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = C.bg; g.fillRect(0, 0, W, H);
  g.fillStyle = C.line; g.fillRect(0, 0, W, 10); g.fillStyle = C.amber; g.fillRect(0, 0, (W * t) / TOTAL, 10);
  T(DATA.script.tag, 44, 104, 36, C.amber); T(DATA.script.title1, 40, 194, 72); T(DATA.script.title2, 40, 304, 98, C.amber);
  g.save(); g.translate(40, 350); rr(0, 0, 1000, 820, 28, C.panel); g.beginPath(); g.roundRect(0, 0, 1000, 820, 28); g.clip();
  const e = k ? ease(t, CUTS[k][0] - 0.02, CUTS[k][0] + 0.22) : 1;
  g.globalAlpha = e; g.translate(0, 46 * (1 - e)); CUTS[k][1](t); g.restore();
  chara("m", cur, t); chara("z", cur, t); caption(cur, t);
}
async function setup(cv) {
  g = cv.getContext("2d");
  await Promise.all(Object.entries(IMAGES).map(async ([k, u]) => { const i = new Image(); i.src = u; await i.decode(); img[k] = i; }));
  const all = JSON.stringify(DATA.script) + draw.toString() + CUTS.map((c) => c[1].toString()).join("") + WORD.join("") + "0123456789.あなた他人すいてる時混んで";
  await Promise.all([`900 40px ${SANS}`, `700 40px ${SANS}`, `700 40px "JetBrains Mono"`, `800 40px "JetBrains Mono"`].map((f) => document.fonts.load(f, all)));
}
