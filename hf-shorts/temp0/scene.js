/* draw(t): 時刻 t 秒の1コマを canvas に描く。前のコマに依存しない。
   色の決まり: 揃っている間は冷たい背景と墨色だけ。答えがズレた所だけ、熱い色（HEAT）になる。
   文字の下限は 40px。飾りの枠・影・バッジは使わない。 */
const W = 1080, H = 1920, L = DATA.script.lines, TM = DATA.timing.lines, TOTAL = DATA.timing.total;
const ICE = "#DCE8EE", INK = "#0B1C2C", MID = "#8FA6B4", PALE = "#C3D4DD", HEAT = "#FF4316", WHITE = "#FFFFFF";
const COLD = { bg: ICE, fg: INK }, HOT = { bg: HEAT, fg: WHITE };
const SANS = '"LINE Seed JP"', MONO = '"IBM Plex Mono"';
const M = 72; // 左右の余白
const s = (i) => TM[i].start, p = (i, j) => (j < 0 ? TM[i].start : TM[i].start + TM[i].pauses[j]);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lin = (t, a, b, x = 0, y = 1) => x + (y - x) * clamp((t - a) / (b - a));
const out = (k) => (k >= 1 ? 1 : 1 - 2 ** (-10 * k));
const inout = (k) => (k < 0.5 ? 16 * k ** 5 : 1 - (-2 * k + 2) ** 5 / 2);
const ease = (t, a, d, x = 0, y = 1) => x + (y - x) * out(clamp((t - a) / d));
const move = (t, a, d, x = 0, y = 1) => x + (y - x) * inout(clamp((t - a) / d));
const rand = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
let g; const img = {};

function font(size, o = {}) {
  g.font = o.mono ? `600 ${size}px ${MONO}` : `${o.w || 800} ${size}px ${SANS}`;
  g.letterSpacing = `${(o.track ?? (size > 90 ? -0.03 : -0.01)) * size}px`;
}
const width = (str, size, o) => { font(size, o); return g.measureText(str).width; };
function T(str, x, y, size, color, o = {}) {
  font(size, o); g.textAlign = o.align || "left"; g.textBaseline = "alphabetic"; g.fillStyle = color; g.fillText(str, x, y);
}
/** 行の下端から、せり上がって出る文字 */
function rise(str, x, y, size, color, t, at, o = {}) {
  const k = ease(t, at, o.d || 0.5); if (t < at) return;
  g.save(); g.beginPath(); g.rect(-50, y - size * 1.02, W + 100, size * 1.28); g.clip(); T(str, x, y + size * 1.25 * (1 - k), size, color, o); g.restore();
}
const box = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
function path(pts, color, lw, k = 1, cap = "butt") {
  let len = 0; const seg = pts.slice(1).map((q, i) => { const d = Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]); len += d; return d; });
  let rest = len * clamp(k); if (rest <= 0) return;
  g.strokeStyle = color; g.lineWidth = lw; g.lineCap = cap; g.lineJoin = "round"; g.beginPath(); g.moveTo(...pts[0]);
  for (let i = 0; i < seg.length && rest > 0; i++) { const r = Math.min(1, rest / seg[i]), a = pts[i], b = pts[i + 1]; g.lineTo(a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r); rest -= seg[i]; }
  g.stroke();
}
const note = (str) => T(str, M, 1168, 40, INK, { w: 700 });

/* ===== 場面（舞台は y 230〜1200） ===== */
// 0: 同じ質問に、2つの答え
const HEATED = () => 1.75;
function hook(t) {
  const split = 0.55, k = move(t, HEATED(), 0.4);
  const answer = (i, hot) => {
    const y = 262 + i * 494, col = hot ? WHITE : INK;
    T(i ? "2回目" : "1回目", M, y + 58, 48, col, { w: 700 });
    const a = "Feynman was born", b = "on May 11, 1918, in", n = Math.floor(lin(t, 0, split - 0.05, 27, 35.9));
    T(a.slice(0, n), M, y + 158, 66, col, { mono: 1 }); T(b.slice(0, Math.max(0, n - a.length)), M, y + 244, 66, col, { mono: 1 });
    rise(i ? "New York City" : "Queens", M - 4, y + 384, 114, i ? (hot ? WHITE : HEAT) : INK, t, split);
  };
  answer(0, false); answer(1, false);
  if (k > 0) { g.save(); g.beginPath(); g.rect(0, 740, W, 480 * k); g.clip(); box(0, 740, W, 480, HEAT); answer(1, true); g.restore(); }
  if (k < 1) box(M, 738, (W - 2 * M), 4, INK);
  const ne = p(0, 1) + 0.02, q = ease(t, ne, 0.45); // 「間違い」で、等しくない記号
  if (t > ne) { g.save(); g.translate(888, 742); g.scale(1.5 - 0.5 * q, 1.5 - 0.5 * q); g.globalAlpha = clamp((t - ne) / 0.08); g.fillStyle = INK; g.beginPath(); g.arc(0, 0, 128, 0, 7); g.fill(); path([[-66, -28], [66, -28]], WHITE, 24); path([[-66, 28], [66, 28]], WHITE, 24); path([[40, -84], [-40, 84]], WHITE, 24, lin(t, ne + 0.25, ne + 0.45)); g.restore(); }
}
// 1: 温度を 1→0。1位だけが残る（softmax を実際に計算）
const LOGIT = [2.0, 1.6, 1.15, 0.6];
function softmax(temp) { const e = LOGIT.map((z) => Math.exp((z - 2) / temp)), S = e.reduce((a, b) => a + b); return e.map((x) => x / S); }
function argmax(t) {
  const Tm = 1 - move(t, s(1) + 0.75, 1.5) * 0.985, P = softmax(Tm), shown = Tm < 0.05 ? "0" : Tm.toFixed(1);
  T("温度", M, 372, 84, INK); T(shown, M + 190, 372, 168, INK);
  const x0 = 560, x1 = W - M; box(x0, 326, x1 - x0, 8, PALE); g.fillStyle = INK; g.beginPath(); g.arc(x0 + (x1 - x0) * clamp((Tm - 0.015) / 0.985), 330, 28, 0, 7); g.fill();
  const base = 1090, cw = 204, gap = 40;
  P.forEach((v, i) => {
    const x = M + i * (cw + gap), h = Math.max(6, 520 * v), c = i ? MID : INK;
    box(x, base - h, cw, h, c); const pc = Math.round(v * 100);
    T(String(pc) + "%", i ? x + cw / 2 : x, base - h - 26, i ? 60 : 60 + 44 * clamp((v - 0.4) / 0.6), i ? MID : INK, { align: i ? "center" : "left" });
    T("ABCD"[i], x + cw / 2, base + 82, 64, i ? MID : INK, { align: "center" });
  });
}
// 2: 1000回を点で並べる。80種類の色分けは作図用（最多は公表値の78回）
const KIND = (() => { const a = []; for (let i = 0; i < 1000; i++) a.push(i < 78 ? 0 : i < 157 ? i - 77 : 1 + Math.floor(rand(i) ** 1.6 * 79)); for (let i = 999; i > 0; i--) { const j = Math.floor(rand(i + 5000) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; })();
const TINT = Array.from({ length: 80 }, (_, k) => `hsl(${8 + rand(k + 9) * 26} 100% ${38 + rand(k + 77) * 44}%)`);
function matrix(n, y0, colorAt, sizeAt = () => 1) {
  const cols = 40, cell = (W - 2 * M) / cols;
  for (let i = 0; i < n; i++) { const c = i % cols, r = Math.floor(i / cols), q = cell * 0.72 * sizeAt(c, r); box(M + c * cell + (cell - q) / 2, y0 + r * cell + (cell - q) / 2, q, q, colorAt(i, c, r)); }
}
function thousand(t) {
  const n = Math.floor(1000 * move(t, s(2) + 0.05, 2.1)), c0 = p(2, 1) + 0.15;
  T(String(n), M - 6, 440, 230, INK); T("回", M + width(String(n), 230) + 6, 440, 92, INK, { w: 700 });
  matrix(n, 510, (i, c, r) => (t > c0 + (c + r) * 0.011 ? TINT[KIND[i]] : INK), (c, r) => 1 + 0.35 * Math.sin(Math.PI * lin(t, c0 + (c + r) * 0.011, c0 + 0.25 + (c + r) * 0.011)));
  note("Thinking Machines Lab の実験（Qwen3-235B）");
}
function eighty(t) {
  const a = p(2, 2) - 0.1, z = 1 + 0.035 * (t - a);
  g.save(); g.translate(W / 2, 760); g.scale(z, z); T("80", -20, 190, 660, WHITE, { align: "center", track: -0.05 }); g.restore();
  rise("通りの答え", W / 2, 1140, 132, WHITE, t, a + 0.12, { align: "center" });
}
// 4: 1本の線が、103個目で割れる
function branch(t) {
  const n = Math.floor(lin(t, s(4) + 0.1, p(4, 0), 1, 102)), sp = p(4, 1) + 0.35, k = move(t, sp, 0.7), split = t >= sp;
  T(split ? "103" : String(n), M - 6, 430, 220, INK);
  const w = width(split ? "103" : String(n), 220); T("トークン目", M + w + 14, 430, 72, INK);
  if (!split && n >= 102) rise("全部同じ", W - M, 330, 72, INK, t, p(4, 0) + 0.02, { align: "right" });
  const x = 380, y1 = 720;
  path([[x, 480], [x, 480 + (y1 - 480) * (n / 102)]], INK, 64);
  if (split) {
    path([[x, y1 - 1], [x, 850]], INK, 64, k);
    const c = []; for (let i = 0; i <= 30; i++) { const u = i / 30, e = u * u * (3 - 2 * u); c.push([x + 26 + 400 * e, 640 + 210 * u]); } path(c, HEAT, 10, k);
  }
  const a = p(4, 2) - 0.15, b = p(4, 3) - 0.1;
  const cnt = (n, cx, col, at) => { const w = width(n, 170), u = width("回", 76, { w: 700 }), l = cx - (w + u + 8) / 2; rise(n, l, 1000, 170, col, t, at); rise("回", l + w + 8, 1000, 76, col, t, at, { w: 700 }); };
  cnt("992", x, INK, a); rise("Queens", x, 1078, 58, INK, t, a + 0.08, { align: "center", w: 700 });
  cnt("8", 796, HEAT, b); rise("New York City", 796, 1078, 58, HEAT, t, b + 0.08, { align: "center", w: 700 });
  note("Thinking Machines Lab の実験（Qwen3-235B）");
}
/** 指数を上付きにした数式。[文字, 上付きか] の並び */
function expr(parts, x, y, size, color) { for (const [str, up] of parts) { const z = up ? size * 0.58 : size; T(str, x, y - (up ? size * 0.4 : 0), z, color, { track: 0 }); x += width(str, z, { track: 0 }); } return x; }
// 6: かっこの位置だけ違う足し算
function order(t) {
  const rows = [[p(6, 0) - 0.1, [["(0.1 + 10"], ["20", 1], [")"], [" − 10"], ["20", 1]], String((0.1 + 1e20) - 1e20), HEAT], [p(6, 0) + 0.75, [["0.1 + "], ["(10"], ["20", 1], [" − 10"], ["20", 1], [")"]], String(0.1 + (1e20 - 1e20)), INK]];
  if (t < p(6, 0) + 0.1) { const k = 1 - ease(t, p(6, 0) - 0.1, 0.3); g.save(); g.globalAlpha = k; rise("足す順番", W / 2, 790, 220, INK, t, s(6), { align: "center" }); g.restore(); }
  rows.forEach(([at, e, r, c], i) => {
    const y = 262 + i * 490, k = ease(t, at, 0.5); if (t < at) return;
    g.save(); g.beginPath(); g.rect(0, y, W, 160); g.clip(); expr(e, M, y + 100 + 150 * (1 - k), 88, INK); g.restore();
    rise("=", M, y + 370, 150, INK, t, at + 0.35); rise(r, M + 140, y + 390, 290, c, t, at + 0.35);
  });
  if (t > p(6, 0) + 0.5) box(M, 724, (W - 2 * M) * ease(t, p(6, 0) + 0.5, 0.6), 4, INK);
}
// 7: 0.1 が桁からはみ出して消える
function digits(t) {
  const cw = (W - 2 * M) / 21, cut = s(7) + 0.45, go = p(7, 1) - 0.05, k = ease(t, cut, 0.6), y = 560;
  T("10", M, 382, 130, INK); T("20", M + 158, 322, 72, INK); rise("+ 0.1", M + 290, 382, 130, HEAT, t, s(7) + 0.05);
  "100000000000000000000".split("").forEach((d, i) => T(d, M + i * cw + cw / 2, y, 62, i < 16 ? INK : k > 0.3 ? MID : INK, { align: "center", track: 0 }));
  path([[M, y + 34], [M, y + 62], [M + 16 * cw, y + 62], [M + 16 * cw, y + 34]], INK, 8, k); rise("覚えていられるのは約16桁", M, y + 142, 58, INK, t, cut + 0.15);
  const e = clamp((t - go) / 1.1), drop = 420 * e * e;
  if (e < 1) { g.save(); g.beginPath(); g.rect(0, 720, W, 500); g.clip(); g.globalAlpha = 1 - clamp((e - 0.75) * 4); T("0.1", W - M, 900 + drop, 170 * (1 - 0.3 * e), HEAT, { align: "right" }); g.restore(); }
  rise("0.1 は消える", M, 1060, 158, INK, t, p(7, 1) + 1.0);
}
// 8: 同じ計算は、何度やっても同じ
function same(t) {
  rise("同じGPU、同じ計算", M, 350, 96, INK, t, s(8) + 0.1);
  for (let i = 0; i < 5; i++) { const a = s(8) + 0.7 + i * 0.32, y = 540 + i * 146; if (t < a) continue; T(`${i + 1}回目`, M, y - 12, 56, MID); rise("58.99", W - M, y, 150, INK, t, a, { align: "right" }); }
}
// 9: 他人の質問と一緒に計算される
function batch(t) {
  const cw = 104, gap = (W - 2 * M - 8 * cw) / 7, y = 720, big = p(9, 2) + 0.05;
  g.save(); if (t < big + 0.2) { g.globalAlpha = 1 - ease(t, big - 0.05, 0.2); T("あなたの質問", M + 3 * (cw + gap) + cw / 2, 400 + 0 * t, 64, INK, { align: "center" }); path([[M + 3 * (cw + gap) + cw / 2, 430], [M + 3 * (cw + gap) + cw / 2, 690]], INK, 5, lin(t, s(9) + 0.2, s(9) + 0.6)); } g.restore();
  rise("バッチ", M - 8, 560, 290, INK, t, big);
  for (let i = 0; i < 8; i++) {
    const me = i === 3, a = me ? s(9) + 0.15 : p(9, 1) + 0.05 + (i > 3 ? i - 1 : i) * 0.1; if (t < a) continue;
    const k = ease(t, a, 0.55), press = 1 - 0.5 * Math.sin(Math.PI * clamp((t - big + 0.1) / 0.4)) * 0.12;
    box(M + i * (cw + gap), y - 900 * (1 - k), cw, 190 * press, me ? INK : MID);
  }
  const gk = ease(t, p(9, 1) - 0.3, 0.6); box(M, 940, (W - 2 * M) * gk, 150, INK); if (gk > 0.9) T("GPU", W / 2, 1043, 84, ICE, { align: "center" });
}
// 10: 束の大きさで足す順番が変わる。値は32ビット小数で実際に計算
const F = Math.fround, V = [7.85, 7.11, 29.87, 14.16].map(F);
const SEQ = F(F(F(V[0] + V[1]) + V[2]) + V[3]), PAIR = F(F(V[0] + V[1]) + F(V[2] + V[3]));
const f32 = (x) => { for (let n = 4; n < 10; n++) if (F(+x.toPrecision(n)) === x) return String(+x.toPrecision(n)); };
function tree(t) {
  [["すいている時", 1, s(10) + 0.05], ["混んでいる時", 8, s(10) + 0.55]].forEach(([name, n, a, ], i) => {
    const y = 250 + i * 486, x = (j) => M + 90 + j * 252, go = p(10, 0) - 0.1 + i * 0.35, k = lin(t, go, go + 0.75), hot = i === 1;
    rise(name, M, y + 62, 62, INK, t, a);
    for (let j = 0; j < n; j++) { const b = a + 0.15 + j * 0.04; if (t > b) box(W - M - 34 - (n - 1 - j) * 48, y + 14 + 50 * (1 - ease(t, b, 0.35)), 34, 50 * ease(t, b, 0.35), j === (n === 1 ? 0 : 3) ? INK : MID); }
    V.forEach((v, j) => rise(v.toFixed(2), x(j), y + 158, 72, INK, t, a + 0.3 + j * 0.05, { align: "center" }));
    const c = hot ? HEAT : INK, y0 = y + 184, h = 38, lw = 8, q = (m, d = 1) => clamp(k * 3 - m) / d;
    const br = (x1, ya, x2, yb, yc, m) => { const mid = (x1 + x2) / 2; path([[x1, ya], [x1, yc], [mid, yc]], c, lw, q(m)); path([[x2, yb], [x2, yc], [mid, yc]], c, lw, q(m)); return mid; };
    const m1 = br(x(0), y0, x(1), y0, y0 + h, 0);
    let end;
    if (i === 0) { const m2 = br(m1, y0 + h, x(2), y0, y0 + 2 * h, 1); end = br(m2, y0 + 2 * h, x(3), y0, y0 + 3 * h, 2); }
    else { const m2 = br(x(2), y0, x(3), y0, y0 + h, 0); end = br(m1, y0 + h, m2, y0 + h, y0 + 3 * h, 1.5); }
    rise(f32(i ? PAIR : SEQ), W / 2, y + 430, 144, c, t, go + 0.72, { align: "center" });
  });
  box(M, 724, W - 2 * M, 4, INK);
}
// 11: 1位と2位が入れ替わる
function flip(t) {
  const sw = p(11, 0) + 0.05, k = move(t, sw, 0.55);
  [["Queens", k, k > 0.5 ? "21.4061" : "21.4063", INK], ["New York City", 1 - k, "21.4062", HEAT]].sort((a, b) => a[1] - b[1]).reverse().forEach(([name, pos, val, c]) => {
    const y = 250 + pos * 440, first = pos < 0.5;
    T(name, M + 204, y + 122, 88, c); T(val, M + 200, y + 296, 150, first ? c : MID);
  });
  T("1", M, 250 + 270, 250, INK); T("2", M, 690 + 270, 250, MID); box(M, 640, W - 2 * M, 4, INK);
  note("スコアの値は説明用の例");
}
// 12: 全部そろう。代わりに遅い
function fix(t) {
  const ok = p(12, 0) - 0.15, up = 0;
  matrix(1000, 510, (i, c, r) => (t > ok + (c + r) * 0.009 ? INK : TINT[KIND[i]]));
  if (t < ok) T("足す順番を固定", M, 400, 120, INK); else rise("1000回、一致", M - 4, 420, 144, INK, t, ok + 0.15);
  note("Thinking Machines Lab の実験（Qwen3-235B）");
}
function slower(t) {
  const a = p(12, 2) - 0.25, b = p(12, 3) - 0.1, full = W - 2 * M;
  [["ふつう", 26, a, MID], ["順番を固定", 42, b, INK]].forEach(([n, v, at, c], i) => {
    const y = 262 + i * 440; if (t < at) return; const k = move(t, at, 0.7);
    T(n, M, y + 90, 72, INK); T(`${Math.round(v * k)}秒`, W - M, y + 160, 190, c, { align: "right" }); box(M, y + 200, full * (v / 42) * k, 150, c);
  });
  note("Qwen3-8B、GPU1枚で1000件を処理した時間");
}
// 13: まとめ
function notRandom(t) { T("乱数", W / 2, 860, 400, INK, { align: "center" }); const k = ease(t, s(13) + 0.75, 0.35); box(110, 700, (W - 220) * k, 34, HEAT); }
function culprit(t) {
  const a = p(13, 0) - 0.1;
  rise("混み具合", W / 2, 560, 226, WHITE, t, a, { align: "center", d: 0.6 });
  ["足す順番が変わる", "答えが変わる"].forEach((n, i) => { const w = a + 0.55 + i * 0.4, y = 800 + i * 220; path([[W / 2, y - 180], [W / 2, y - 96]], WHITE, 10, lin(t, w - 0.1, w + 0.15)); rise(n, W / 2, y, 104, WHITE, t, w, { align: "center" }); });
}
const CUTS = [[0, hook, COLD], [s(1), argmax, COLD], [s(2), thousand, COLD], [p(2, 2) - 0.1, eighty, HOT], [s(4), branch, COLD], [s(6), order, COLD], [s(7), digits, COLD], [s(8), same, COLD], [s(9), batch, COLD], [s(10), tree, COLD], [s(11), flip, COLD], [s(12), fix, COLD], [p(12, 1) + 0.3, slower, COLD], [s(13), notRandom, COLD], [p(13, 0) - 0.1, culprit, HOT]];

/* ===== 字幕と立ち絵 ===== */
function caption(cur, t, th) {
  const pg = L[cur].pages; let k = 0; while (k < pg.length - 1 && t >= p(cur, pg[k + 1][1]) - 0.06) k++;
  const at = k ? p(cur, pg[k][1]) - 0.06 : s(cur) - 0.03, rows = pg[k][0].split("\n"), size = 66;
  const y = rows.length > 1 ? 1312 : 1354, up = cur + k ? 16 * (1 - ease(t, at, 0.22)) : 0;
  rows.forEach((r, i) => T(r, W / 2, y + i * 86 + up, size, th.fg, { align: "center" }));
}
function chara(who, cur, t) {
  const talk = L[cur].who === who; let k = cur; while (k >= 0 && L[k].who !== who) k--;
  const d = t - TM[cur].start, open = talk && TM[cur].mouth.some(([a, b]) => d >= a - 0.02 && d < a + (b - a) * 0.72);
  const im = img[`${who}_${k >= 0 ? L[k].face : "normal"}${open ? "_talk" : ""}`], h = who === "z" ? 700 : 730, w = (h * im.width) / im.height;
  // 話している方が前に出る。黙っている方は少し沈む
  const start = TM[cur].start, prev = cur > 0 && L[cur - 1].who === who, f = talk ? (prev || !cur ? 1 : ease(t, start - 0.03, 0.35)) : !cur ? 0 : prev ? 1 - ease(t, start - 0.03, 0.35) : 0;
  const nod = talk ? Math.sin(d * 7) * 3 * Math.exp(-d * 0.6) : 0, z = 0.86 + 0.14 * f;
  g.save(); g.translate(who === "z" ? 770 : 290, 1452 + h + 34 * (1 - f) + nod); g.scale(z, z); g.drawImage(im, -w / 2, -h, w, h); g.restore();
}
function frame(t, c, th) {
  box(0, 0, W, H, th.bg); g.save(); g.beginPath(); g.rect(0, 216, W, 1010); g.clip(); c[1](t); g.restore();
}
function over(t, cur, th) { T(DATA.script.title, W / 2, 172, 62, th.fg, { align: "center" }); caption(cur, t, th); chara("m", cur, t); chara("z", cur, t); }
function draw(t) {
  let cur = 0; while (cur < L.length - 1 && t >= s(cur + 1) - 0.03) cur++;
  let k = 0; while (k < CUTS.length - 1 && t >= CUTS[k + 1][0] - 0.03) k++;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  const c = CUTS[k], pv = CUTS[k - 1], e = k ? move(t, c[0] - 0.03, 0.34) : 1;
  if (e >= 1) { frame(t, c, c[2]); return over(t, cur, c[2]); }
  if (c[2] !== pv[2]) { // 熱い画面との境目は、全面を下から塗り替える
    frame(t, pv, pv[2]); over(t, cur, pv[2]);
    g.save(); g.beginPath(); g.rect(0, H * (1 - e), W, H * e); g.clip(); frame(t, c, c[2]); over(t, cur, c[2]); g.restore(); return;
  }
  box(0, 0, W, H, c[2].bg); g.save(); g.beginPath(); g.rect(0, 216, W, 1010); g.clip(); // 同じ背景どうしは、舞台だけ横に送る
  g.save(); g.translate(-W * e, 0); pv[1](t); g.restore(); g.translate(W * (1 - e), 0); c[1](t); g.restore(); over(t, cur, c[2]);
}
async function setup(cv) {
  g = cv.getContext("2d");
  await Promise.all(Object.entries(IMAGES).map(async ([k, u]) => { const i = new Image(); i.src = u; await i.decode(); img[k] = i; }));
  const all = JSON.stringify(DATA.script) + CUTS.map((c) => c[1].toString()).join("") + "ABCD0123456789.%回目 −()+=";
  await Promise.all([`800 40px ${SANS}`, `700 40px ${SANS}`, `600 40px ${MONO}`].map((f) => document.fonts.load(f, all)));
}
