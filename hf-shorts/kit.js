/* 共通の道具（文字、字幕、立ち絵、場面の切り替え）。場面は各フォルダの scene.js に書き、CUTS に [開始秒, 関数, 配色] を並べる。
   draw(t): 時刻 t 秒の1コマを canvas に描く。前のコマに依存しない。
   色の決まり: 冷たい背景と墨色だけ。変わった所だけ、熱い色（HEAT）になる。
   文字の下限は 40px。飾りの枠・影・バッジは使わない。 */
const W = 1080, H = 1920, L = DATA.script.lines, TM = DATA.timing.lines, TOTAL = DATA.timing.total;
const ICE = "#DCE8EE", INK = "#0B1C2C", MID = "#8FA6B4", PALE = "#C3D4DD", HEAT = "#FF4316", WHITE = "#FFFFFF";
const COLD = { bg: ICE, fg: INK }, HOT = { bg: HEAT, fg: WHITE };
const SANS = '"LINE Seed JP"', MONO = '"IBM Plex Mono"';
const M = 72, FULL = W - 2 * M; // 左右の余白と、その内側の幅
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

const clip = {};
/** 引用映像の、開始から sec 秒のコマを (x,y,w,h) いっぱいに切り抜いて置く。z は拡大率 */
function footage(name, sec, x, y, w, h, z = 1, cy = 0.5) {
  const f = clip[name], m = f[Math.max(0, Math.min(f.length - 1, Math.floor(sec * 30)))], r = Math.max(w / m.width, h / m.height) * z, sw = w / r, sh = h / r;
  g.drawImage(m, (m.width - sw) / 2, (m.height - sh) * cy, sw, sh, x, y, w, h);
}

/** 横棒の比べ。rows = [名前, 値, 出る秒, 色]。y0 は1本目の名前の高さ、step は間隔、h は棒の太さ、max は棒が画面の幅いっぱいになる値、unit は単位 */
function bars(t, rows, y0, step, h, max = 75, unit = "%", digits = 1) {
  rows.forEach(([n, v, at, c], i) => {
    const y = y0 + i * step, k = move(t, at, 0.65); if (t < at) return;
    T(n, M, y, 60, INK); T((v * k).toFixed(digits) + unit, W - M, y + 6, 124, c, { align: "right" }); box(M, y + 40, FULL * (v / max) * k, h, c);
  });
}
/** 締めの場面。a から2行の誘い、b から見出し、btn で登録ボタンが出て押される */
function subscribe(t, a, b, btn, l1, l2) {
  const at = btn + 0.62, done = t >= at + 0.06;
  if (t < b) { rise(l1, W / 2, 560, Math.min(190, (190 * (W - 2 * M)) / width(l1, 190)), WHITE, t, a + 0.1, { align: "center" }); rise(l2, W / 2, 860, Math.min(256, (256 * (W - 2 * M)) / width(l2, 256)), WHITE, t, a + 0.5, { align: "center" }); return; }
  rise("AIの中身を", W / 2, 440, 172, WHITE, t, b, { align: "center" }); rise("数字で見る", W / 2, 660, 172, WHITE, t, b + 0.3, { align: "center" });
  const c = btn - 0.1, k = ease(t, c, 0.45); if (t < c) return;
  const z = (0.7 + 0.3 * k) * (1 - 0.07 * Math.sin(Math.PI * clamp((t - at + 0.1) / 0.28))), w = 800, h = 220;
  g.save(); g.globalAlpha = clamp((t - c) / 0.1); g.translate(W / 2, 930); g.scale(z, z); g.fillStyle = done ? INK : WHITE; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, h / 2); g.fill();
  T(done ? "登録済み" : "チャンネル登録", 0, 36, 100, done ? WHITE : HEAT, { align: "center" }); g.restore();
  const m = move(t, c + 0.15, 0.5), dn = 14 * Math.sin(Math.PI * clamp((t - at + 0.1) / 0.28)), x = 1130 - 330 * m, y = 1230 - 260 * m + dn; // カーソル
  g.save(); g.translate(x, y); g.scale(5, 5); g.beginPath(); [[0, 0], [0, 24], [6, 19], [10, 28], [14, 26], [10, 17], [18, 17]].forEach((q, i) => (i ? g.lineTo(...q) : g.moveTo(...q))); g.closePath(); g.lineJoin = "round"; g.lineWidth = 3; g.strokeStyle = WHITE; g.stroke(); g.fillStyle = INK; g.fill(); g.restore();
}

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
  await Promise.all(Object.entries(typeof CLIPS === "undefined" ? {} : CLIPS).map(async ([k, n]) => { clip[k] = await Promise.all(Array.from({ length: n }, (_, i) => new Promise((r) => { const m = new Image(); m.onload = () => r(m); m.src = `clips/${k}/${String(i + 1).padStart(4, "0")}.jpg`; }))); }));
  const all = (typeof EXTRA === "undefined" ? "" : EXTRA) + JSON.stringify(DATA.script) + CUTS.map((c) => c[1].toString()).join("") + subscribe + "答えはここに。次の動画で ABCD0123456789.%回目 −()+=";
  await Promise.all([`800 40px ${SANS}`, `700 40px ${SANS}`, `600 40px ${MONO}`].map((f) => document.fonts.load(f, all)));
}
