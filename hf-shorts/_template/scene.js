/* 書き方の見本。このまま使わず、場面は題材ごとに考え直す。
   オレンジ（HEAT / HOT）が何を指すかを、最初に1つだけ決めて、ここに書く: 続けた時の確率 */
// 0,1: 問い
function hook(t) {
  rise("正解率", M, 420, 110, INK, t, s(0) + 0.05); rise("95%", W / 2, 780, 400, INK, t, s(0) + 0.2, { align: "center" });
  rise("20回続けると？", W / 2, 1080, 130, HEAT, t, p(0, 0) + 0.1, { align: "center" });
}
// 2: 0.95 を回数だけかける。値はここで計算する
function multiply(t) {
  const at = [s(2) + 0.2, p(2, 1), p(2, 2)];
  bars(t, [1, 5, 20].map((n, i) => [`${n}回続けて正解`, 100 * 0.95 ** n, at[i] + 0.05, n === 20 ? HEAT : MID]), 350, 280, 120, 100, "%", 0);
  note("0.95 を回数だけかけた値");
}
// 3: まとめ
function recap(t) {
  rise("全部正解", M, 520, 110, INK, t, s(3) + 0.1); rise("36%", W - M, 520, 190, MID, t, s(3) + 0.2, { align: "right" });
  box(M, 640, FULL * ease(t, s(3) + 0.3, 0.5), 4, INK);
  rise("失敗あり", M, 900, 110, INK, t, s(3) + 0.8); rise("64%", W - M, 900, 190, HEAT, t, s(3) + 0.9, { align: "right" });
}
const join = (t) => subscribe(t, s(4), p(4, 1), p(4, 3), "次の動画も", "数字で");
const CUTS = [[0, hook, COLD], [s(2), multiply, COLD], [s(3), recap, COLD], [s(4), join, HOT]];
