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
export const PERSON = P.person_kgf;
export const START_KGF = P.mass_t * P.start_kgf_per_t; // 90
export const RUN_KGF = P.mass_t * P.run_kgf_per_t; // 45
export const TRUCK_PEOPLE = Math.ceil((P.mass_t * P.truck_kgf_per_t) / P.person_kgf);
const M = P.mass_t * 1000, g = 9.81;

// 引いている人数
export const people = (t: number) => {
  if (t < L.n02.at + 0.3) return 0;
  if (t < L.n05.at) return 1;
  if (t < L.n06.at) return 2;
  if (t < L.n10.at) return 3;
  return 2;
};
// 人が加わってから力が立ち上がるまで 0.5 秒
export const pull = (t: number) => {
  const ramps = [L.n02.at + 0.3, L.n05.at, L.n06.at].map((a, i) => ({ a, f: PERSON * (i + 1) }));
  let f = 0;
  for (const r of ramps) if (t >= r.a) f = r.f - PERSON * (1 - Math.min(1, (t - r.a) / 0.5));
  if (t < L.n02.at + 0.3) f = 0;
  if (t >= L.n10.at) f = PERSON * 3 - PERSON * Math.min(1, (t - L.n10.at) / 0.4);
  return f;
};
export const T_MOVE = L.n07.at - 0.25;
// 位置 (m) と速さ: 数値積分（1/600 秒）
const DT = 1 / 600;
const table: { x: number; v: number }[] = [];
{
  let x = 0, v = 0;
  for (let i = 0; i <= Math.ceil(DURATION / DT); i++) {
    const tt = i * DT;
    table.push({ x, v });
    if (tt >= T_MOVE) {
      const a = ((pull(tt) - RUN_KGF) * g) / M;
      v = Math.max(0, v + a * DT);
      x += v * DT;
    }
  }
}
export const motion = (t: number) => table[Math.min(table.length - 1, Math.max(0, Math.round(t / DT)))];
