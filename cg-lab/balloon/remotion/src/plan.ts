// ナレーションの長さから時間軸を決める（すべての数字はここから）
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";

const D = durations as Record<string, number>;
const G = edit.gaps as Record<string, number>;
export type Line = { id: string; text: string; at: number; end: number };
let t = edit.start;
export const LINES: Line[] = script.lines.map((l) => {
  const at = t;
  t += D[l.id] + G[l.id];
  return { id: l.id, text: l.text, at, end: at + D[l.id] };
});
export const DURATION = Math.ceil((t + 0.4) * 10) / 10;
export const L = Object.fromEntries(LINES.map((l) => [l.id, l])) as Record<string, Line>;

const P = edit.physics;
const r = P.balloon_d_m / 2;
const VOL_L = (4 / 3) * Math.PI * r ** 3 * 1000;
export const LIFT_G = VOL_L * (P.rho_air - P.rho_he) - P.rubber_g; // 1個で軽くなる重さ (g)
export const N_FLOAT = Math.ceil((P.mass_kg * 1000) / LIFT_G); // 体重計が 0 になる個数
export const N_MAX = N_FLOAT + 140;
export const MASS = P.mass_kg;

const smooth = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const ramp = (t: number, a: number, b: number, n0: number, n1: number, k = 2.2) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  // 個数は指数的に増やす（少ないうちはゆっくり）
  return n0 * Math.pow(n1 / n0, Math.pow(smooth(x), k / 2.2));
};

// 時刻 t の風船の数
export const count = (t: number): number => {
  if (t < L.n03.at + 0.6) return 0;
  if (t < L.n05.at) return 1;
  if (t < L.n06.at) return Math.round(ramp(t, L.n05.at, L.n05.end, 1, 100));
  if (t < L.n07.at) return Math.round(ramp(t, L.n06.at, L.n06.end - 0.3, 100, 1000));
  if (t < L.n08.at) return Math.round(ramp(t, L.n07.at, L.n08.at, 1000, 4300));
  const tz = L.n08.at + 1.6; // ここで 0 kg
  if (t < tz) return Math.round(ramp(t, L.n08.at, tz, 4300, N_FLOAT));
  return Math.round(Math.min(N_MAX, N_FLOAT + (t - tz) * 70));
};
export const T_ZERO = L.n08.at + 1.6;
export const reading = (n: number) => Math.max(0, MASS - (n * LIFT_G) / 1000);
// 浮き上がった高さ (m)。0 kg になってから、ゆっくり加速
export const altitude = (t: number) => {
  const s = Math.max(0, t - T_ZERO - 0.25);
  return 0.3 * s * s;
};
