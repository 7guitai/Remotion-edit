/* Opus 5.6 の紹介。オレンジは、いつも 5.6 を指す。引用映像は clips.sh で切り出す。 */
const FULL = W - 2 * M, SHOT = "映像　Anthropic公式発表";
// 0: 撮影に見える映像が、コードだけで描かれている
function hook(t) {
  const at = p(0, 1) + 0.02, k = move(t, at, 0.5);
  footage("syrup", t, 0, 216, W, 890 - 262 * k, 1.02 + 0.006 * t);
  rise("コードだけ", W / 2, 1052, 196, HEAT, t, at + 0.36, { align: "center" }); note(SHOT);
}
function name(t) {
  const a = p(2, 0) - 0.05, z = 1 + 0.03 * (t - a);
  rise("Claude Opus", W / 2, 420, 132, WHITE, t, a + 0.1, { align: "center" });
  g.save(); g.translate(W / 2, 780); g.scale(z, z); T("5.6", -14, 220, 560, WHITE, { align: "center", track: -0.05 }); g.restore();
}
// 2: 液体と光を計算して描く
function made(t) {
  const a = p(2, 2), b = p(2, 2) + 0.95;
  footage("syrup", 10.6 + (t - a), 0, 216, W, 628, 1.02 + 0.01 * (t - a));
  rise("液体", M, 1052, 190, INK, t, a + 0.12); rise("光", M + 430, 1052, 190, INK, t, b); rise("も計算", W - M, 1052, 100, INK, t, p(2, 3), { align: "right" }); note(SHOT);
}
function versus(t) { rise("5.5", W / 2, 640, 440, MID, t, s(3) + 0.05, { align: "center" }); rise("5.6", W / 2, 1130, 440, HEAT, t, s(3) + 0.55, { align: "center" }); }
// 4,5: ジグソーパズル
function puzzle(name, from, at, ver, n, color) {
  return (t) => {
    const k = move(t, at(), 0.45);
    footage(name, t - from(), 0, 216, W, 890 - 262 * k, 1, 0.42);
    rise(ver, M, 1052, 190, color, t, at() + 0.3); rise("完成", W - M - width(n, 190) - 24, 1052, 84, color, t, at() + 0.38, { align: "right" }); rise(n, W - M, 1052, 190, color, t, at() + 0.38, { align: "right" });
    note(SHOT);
  };
}
const puzzle55 = puzzle("p55", () => s(4), () => p(4, 3) + 0.02, "5.5", "0/5", INK);
const puzzle56 = puzzle("p56", () => s(5), () => p(5, 0) - 0.3, "5.6", "5/5", HEAT);
// 6: 同じお題の橋
function bridge(t) {
  const a = s(6);
  footage("b55", t - a, 0, 216, W, 340); footage("b56", t - a, 0, 700, W, 340, 1, 0.35);
  T("5.5", M, 656, 104, INK); rise("5.6", M, 1140, 104, HEAT, t, a + 0.1); T(SHOT, W - M, 1132, 40, INK, { w: 700, align: "right" });
}
/** 横棒の比べ。rows = [名前, 値, 出る秒, 色] */
function bars(t, rows, y0, step, h) {
  rows.forEach(([n, v, at, c], i) => {
    const y = y0 + i * step, k = move(t, at, 0.65); if (t < at) return;
    T(n, M, y, 60, INK); T((v * k).toFixed(1) + "%", W - M, y + 6, 124, c, { align: "right" }); box(M, y + 40, FULL * (v / 75) * k, h, c);
  });
}
function code(t) {
  bars(t, [["Opus 5.5", 47.3, s(7) + 0.35, MID], ["Opus 5.6", 57.6, p(7, 1) - 0.1, HEAT], ["GPT-6.3 Astra", 44.1, p(7, 2) - 0.05, INK]], 350, 280, 120);
  note("コードの試験 FrontierCode 2.0");
}
// 8,9: 値段
function price(t) {
  const x = [600, W - M], at = p(9, 0) - 0.12;
  T("入力", x[0], 316, 64, INK, { align: "right" }); T("出力", x[1], 316, 64, INK, { align: "right" });
  T("5.5", M, 530, 130, MID); T("$4", x[0], 530, 170, MID, { align: "right" }); T("$20", x[1], 530, 170, MID, { align: "right" });
  rise("5.6", M, 780, 130, HEAT, t, s(8) + 0.5);
  if (t < at) T("？", x[1], 780, 170, INK, { align: "right" }); else { rise("$4", x[0], 780, 170, HEAT, t, at, { align: "right" }); rise("$20", x[1], 780, 170, HEAT, t, at + 0.08, { align: "right" }); }
  rise("据え置き", M - 6, 1056, 200, INK, t, at + 0.35); note("API、100万トークンあたり");
}
// 9: 中くらいの設定。柱の高さは点数そのもの
function medium(t) {
  const w = 430, base = 1010, unit = 9.2;
  [["5.5", 31, p(9, 2) + 0.1, MID, M], ["5.6", 56, p(9, 3) + 0.02, HEAT, W - M - w]].forEach(([n, v, at, c, x]) => {
    const k = move(t, at, 0.6), h = v * unit * k; T(n, x + w / 2, base + 96, 88, INK, { align: "center" }); if (t < at) return;
    box(x, base - h, w, h, c); T(Math.round(v * k) + "%", x + w / 2, base - h - 28, 190, c, { align: "center" });
  });
  if (t < p(9, 2) + 0.1) { g.save(); g.globalAlpha = 1; rise("中くらいの設定", W / 2, 620, 132, INK, t, p(9, 1) - 0.02, { align: "center" }); g.restore(); }
  note("FrontierCode 2.0、Medium設定");
}
function all1(t) { rise("全部1位？", W / 2, 820, 208, INK, t, s(10) + 0.02, { align: "center" }); }
function lose(t) {
  bars(t, [["Gemini 4 Neon", 71.0, p(11, 1) + 0.05, INK], ["Opus 5.6", 63.0, p(11, 2) - 0.05, HEAT]], 440, 370, 190);
  note("仕事の自動化 AutomationBench 1.5");
}
// 12: 整数論や暗号の質問は、5.6 の手前で 5.5 へ曲がる
function detour(t) {
  const a = p(12, 1) - 0.05, b = p(12, 3) - 0.05;
  if (t < a) { rise("数学", W / 2, 880, 420, INK, t, s(12) + 0.05, { align: "center" }); return; }
  rise("整数論", M, 390, 170, INK, t, a); rise("暗号", W - M, 390, 170, INK, t, a + 0.75, { align: "right" });
  const x = 790, k = lin(t, a + 1.0, p(12, 2) + 0.05); path([[x, 450], [x, 690]], INK, 40, k);
  const r = []; for (let i = 0; i <= 24; i++) { const u = (i / 24) * Math.PI / 2; r.push([x - 90 + 90 * Math.cos(u), 688 + 90 * Math.sin(u)]); } r.push([290, 778], [290, 860]);
  if (t > b) path(r, INK, 40, move(t, b, 0.6));
  T("5.6", x, 1100, 220, HEAT, { align: "center" }); T("5.5", 290, 1100, 220, t > b + 0.4 ? INK : MID, { align: "center" });
  note("研究レベルの質問が対象");
}
function brake(t) {
  rise("暗号を守る", W / 2, 640, 190, WHITE, t, s(13) + 0.05, { align: "center" }); rise("ブレーキ", W / 2, 930, 256, WHITE, t, p(13, 0) - 0.05, { align: "center" });
}
function recap(t) {
  [["見る力", "0/5", "5/5", s(14) + 0.1], ["コード", "47%", "58%", s(14) + 0.85], ["値段", "", "同じ", p(14, 0) - 0.1]].forEach(([n, x, y, at], i) => {
    const b = 430 + i * 290; rise(n, M, b, 92, INK, t, at); rise(x, 622, b, 96, MID, t, at + 0.1, { align: "right" }); rise(y, W - M, b, 150, HEAT, t, at + 0.2, { align: "right" }); if (i) box(M, b - 205, FULL * ease(t, at, 0.5), 4, INK);
  });
  if (t > p(14, 1)) note("数字はAnthropicの発表値（2026年12月）");
}
// 15: 次に見たくなる疑問。答えは同じチャンネルの「温度0」の回
function why(t) {
  rise("同じ質問", W / 2, 560, 226, INK, t, s(15) + 0.1, { align: "center" }); if (t > p(15, 2) - 0.2) box(M, 690, FULL * ease(t, p(15, 2) - 0.2, 0.5), 4, INK);
  rise("違う答え", W / 2, 960, 226, HEAT, t, p(15, 2) + 0.02, { align: "center" });
}
// 16: 登録ボタンが押される
const PRESS = () => p(16, 3) + 0.62;
function join(t) {
  const a = s(16), b = p(16, 1), at = PRESS(), done = t >= at + 0.06;
  if (t < b) { rise("答えは", W / 2, 560, 190, WHITE, t, a + 0.1, { align: "center" }); rise("ここに。", W / 2, 860, 256, WHITE, t, a + 0.5, { align: "center" }); return; }
  rise("AIの中身を", W / 2, 440, 172, WHITE, t, b, { align: "center" }); rise("数字で見る", W / 2, 660, 172, WHITE, t, b + 0.3, { align: "center" });
  const c = p(16, 3) - 0.1, k = ease(t, c, 0.45); if (t < c) return;
  const z = (0.7 + 0.3 * k) * (1 - 0.07 * Math.sin(Math.PI * clamp((t - at + 0.1) / 0.28))), w = 800, h = 220;
  g.save(); g.globalAlpha = clamp((t - c) / 0.1); g.translate(W / 2, 930); g.scale(z, z); g.fillStyle = done ? INK : WHITE; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, h / 2); g.fill();
  T(done ? "登録済み" : "チャンネル登録", 0, 36, 100, done ? WHITE : HEAT, { align: "center" }); g.restore();
  const m = move(t, c + 0.15, 0.5), dn = 14 * Math.sin(Math.PI * clamp((t - at + 0.1) / 0.28)), x = 1130 - 330 * m, y = 1230 - 260 * m + dn; // カーソル
  g.save(); g.translate(x, y); g.scale(5, 5); g.beginPath(); [[0, 0], [0, 24], [6, 19], [10, 28], [14, 26], [10, 17], [18, 17]].forEach((q, i) => (i ? g.lineTo(...q) : g.moveTo(...q))); g.closePath(); g.lineJoin = "round"; g.lineWidth = 3; g.strokeStyle = WHITE; g.stroke(); g.fillStyle = INK; g.fill(); g.restore();
}
const CUTS = [[0, hook, COLD], [p(2, 0) - 0.05, name, HOT], [p(2, 2) - 0.05, made, COLD], [s(3), versus, COLD], [s(4), puzzle55, COLD], [s(5), puzzle56, COLD], [s(6), bridge, COLD], [p(6, 1) + 0.25, code, COLD], [s(8), price, COLD], [p(9, 1) - 0.02, medium, COLD], [s(10), all1, COLD], [s(11) + 0.6, lose, COLD], [s(12), detour, COLD], [s(13), brake, HOT], [s(14), recap, COLD], [s(15), why, COLD], [s(16), join, HOT]];
