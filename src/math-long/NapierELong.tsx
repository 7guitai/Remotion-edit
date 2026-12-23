import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { lerp, ramp, serif, smooth, Tex } from "../math-shorts/kit";
import { LongProps } from "./timeline";

// 【ネイピア数の正体】ロング（1920×1080）
// 色の意味：ゴールド＝e・増える量・主役 ／ エメラルド＝減っていく量 ／ コーラル＝比べる相手・うまくいかない例 ／ オフホワイト＝基準

const LW = 1920;
const COL = {
  bg: "#0F141C",
  fg: "#F0F4F8",
  gold: "#F59E0B",
  coral: "#F43F5E",
  emerald: "#10B981",
  faint: "rgba(240,244,248,0.35)",
  dim: "rgba(240,244,248,0.12)",
};
const BGM_VOLUME = 0.045;
const E = Math.E;
const E_DIGITS =
  "2.718281828459045235360287471352662497757247093699959574966967627724076630353547594571382178525166427427466391932003059921817413596629043572900334295260595630738132328627943490763233829880753195251019011573834187930702154089149934884167509244761460668082264800168477411853742345442437107539077744992069";

type Pt = { x: number; y: number };

// 決まった並びの乱数（どのフレームから書き出しても同じ結果）
const mulberry = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let r = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
  return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
};
// 自分のものを受け取る人がいない配り方（くじを引き直して作る）
const derangement = (n: number, seed: number): number[] => {
  const rnd = mulberry(seed);
  for (;;) {
    const p = Array.from({ length: n }, (_, i) => i);
    for (let i = n - 1; i > 0; i--) {
      const j = Math.floor(rnd() * (i + 1));
      [p[i], p[j]] = [p[j], p[i]];
    }
    if (p.every((v, i) => v !== i)) return p;
  }
};
const RING30 = derangement(30, 7);
const CARDS13 = derangement(13, 11).map((v) => v + 1);

const ring = (cx: number, cy: number, R: number, n: number): Pt[] =>
  Array.from({ length: n }, (_, i) => {
    const a = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    return { x: cx + R * Math.cos(a), y: cy + R * Math.sin(a) };
  });

// ── 文字 ─────────────────────────────────────────

const Cap: React.FC<{
  x?: number;
  y: number;
  size?: number;
  color?: string;
  opacity: number;
  align?: "center" | "left" | "right";
  weight?: number;
  width?: number;
  children: React.ReactNode;
}> = ({ x = LW / 2, y, size = 46, color = COL.fg, opacity, align = "center", weight = 600, width = 1600, children }) =>
  opacity <= 0.001 ? null : (
    <div
      style={{
        position: "absolute",
        left: align === "center" ? x - width / 2 : align === "left" ? x : x - width,
        width,
        top: y,
        textAlign: align,
        fontFamily: serif,
        fontWeight: weight,
        fontSize: size,
        lineHeight: 1.45,
        letterSpacing: "0.05em",
        color,
        opacity: Math.min(1, opacity),
        transform: `translateY(${(1 - Math.min(1, opacity)) * 8}px)`,
        whiteSpace: "pre",
      }}
    >
      {children}
    </div>
  );

// ── 図の部品 ─────────────────────────────────────────

// 1年を n 回に分けて利息をつける階段（x0〜x1 が1年、y は 1 → 終わりの倍率）
const Stairs: React.FC<{ n: number; x0: number; x1: number; y: (v: number) => number; color: string; width?: number; down?: boolean }> = ({
  n,
  x0,
  x1,
  y,
  color,
  width = 3,
  down = false,
}) => {
  let v = 1;
  let d = `M ${x0} ${y(1)}`;
  for (let i = 1; i <= n; i++) {
    const x = lerp(x0, x1, i / n);
    d += ` H ${x}`;
    v *= down ? 1 - 1 / n : 1 + 1 / n;
    if (i < n || true) d += ` V ${y(v)}`;
  }
  return <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinejoin="round" />;
};

// y = f(x) の曲線
const Curve: React.FC<{
  f: (x: number) => number;
  xa: number;
  xb: number;
  X: (x: number) => number;
  Y: (y: number) => number;
  color: string;
  width?: number;
  k?: number;
  ymax?: number;
  dash?: string;
}> = ({ f, xa, xb, X, Y, color, width = 4, k = 1, ymax = Infinity, dash }) => {
  if (k <= 0) return null;
  const pts: string[] = [];
  const N = 160;
  for (let i = 0; i <= N; i++) {
    const x = lerp(xa, xb, (i / N) * k);
    const v = f(x);
    if (v > ymax) break;
    pts.push(`${X(x).toFixed(1)},${Y(v).toFixed(1)}`);
  }
  return <polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth={width} strokeLinejoin="round" strokeDasharray={dash} />;
};

const Person: React.FC<{ x: number; y: number; s?: number; color?: string; opacity?: number }> = ({ x, y, s = 1, color = COL.fg, opacity = 1 }) => (
  <g opacity={opacity}>
    <circle cx={x} cy={y - 16 * s} r={11 * s} fill={color} />
    <path d={`M ${x - 17 * s} ${y + 18 * s} Q ${x} ${y - 12 * s} ${x + 17 * s} ${y + 18 * s} Z`} fill={color} />
  </g>
);

const Gift: React.FC<{ x: number; y: number; s?: number; color?: string; opacity?: number }> = ({ x, y, s = 1, color = COL.gold, opacity = 1 }) => (
  <g opacity={opacity}>
    <rect x={x - 11 * s} y={y - 9 * s} width={22 * s} height={18 * s} rx={2} fill={color} />
    <rect x={x - 2 * s} y={y - 9 * s} width={4 * s} height={18 * s} fill={COL.bg} opacity={0.6} />
  </g>
);

export const NapierELong: React.FC<LongProps> = ({ lines, starts, durs, voices, bgm, subtitles }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const end = durationInFrames / fps;
  const n = lines.length;
  const keyIndex: Record<string, number> = {};
  lines.forEach((l, i) => {
    if (l.key) keyIndex[l.key] = i;
  });
  const I = (k: string | number) => (typeof k === "number" ? k : keyIndex[k] ?? n);
  // 文 k の開始から f（0〜1）の位置の時刻
  const at = (k: string | number, f = 0) => {
    const i = I(k);
    return i >= n ? end : starts[i] + f * durs[i];
  };
  // 文 a の頭で出て、文 b の頭で消える（0.5秒のフェード）
  const on = (a: string | number, b: string | number, fa = 0) => ramp(t, at(a, fa) - 0.15, 0.5) * (1 - ramp(t, at(b) - 0.5, 0.5));
  const k = (a: string | number, f0 = 0, f1 = 1) => smooth((t - at(a, f0)) / Math.max(0.01, at(a, f1) - at(a, f0)));
  const after = (a: string | number, f = 0) => t >= at(a, f);

  const chapters = lines
    .map((l, i) => ({ i, title: l.chapter }))
    .filter((c): c is { i: number; title: string } => !!c.title && c.title !== "導入");

  // ── 導入：預金の棒 ──
  const BANK = [
    { v: 100, label: "預けたとき", key: "bank" },
    { v: 200, label: "1年に1回", key: "bank1" },
    { v: 225, label: "半年ごと", key: "bank2b" },
    { v: 261.3, label: "毎月", key: "bank12" },
    { v: 271.5, label: "毎日", key: "bank12", f: 0.55 },
  ];
  const bankY = (v: number) => 900 - v * 2.3;

  // ── 第1章：回数を増やしたグラフ ──
  const IG = { x0: 300, x1: 1620, y0: 820, y1: 250 };
  const igx = (nn: number) => lerp(IG.x0 + 40, IG.x1 - 60, Math.log10(nn) / 6);
  const igy = (v: number) => lerp(IG.y0, IG.y1, (v - 1.9) / (2.78 - 1.9));
  const INTEREST = [
    { n: 1, v: 2, s: "2", key: "n124", f: 0.05 },
    { n: 2, v: 2.25, s: "2.25", key: "n124", f: 0.3 },
    { n: 4, v: 2.4414, s: "2.44", key: "n124", f: 0.65 },
    { n: 12, v: 2.613, s: "2.61", key: "n12_365", f: 0.05 },
    { n: 365, v: 2.7146, s: "2.714", key: "n12_365", f: 0.5 },
    { n: 8760, v: 2.71813, s: "2.7181", key: "nhour", f: 0.05 },
    { n: 525600, v: 2.71828, s: "2.71828", key: "nhour", f: 0.5 },
  ];
  const INAME = ["1回", "2回", "4回", "12回", "365回", "1時間ごと", "1分ごと"];

  // ── 第1章：1年の中の階段 ──
  const SG = { x0: 420, x1: 1500, y0: 860, y1: 200 };
  const sgy = (v: number) => lerp(SG.y0, SG.y1, (v - 1) / (2.8 - 1));
  const stairN = after("prop") ? 365 : after("smooth") ? 12 : after("small") ? 4 : after("half") ? 2 : 1;

  // ── 第4章：指数のグラフ ──
  const XG = { x0: 260, x1: 1260, y0: 920, y1: 140 };
  const xX = (x: number) => lerp(XG.x0, XG.x1, (x + 1) / 3);
  const yY = (v: number) => lerp(XG.y0, XG.y1, v / 8);
  const tangent = (b: number, x: number, len = 0.8, color = COL.fg, width = 3) => {
    const v = Math.pow(b, x);
    const s = v * Math.log(b);
    return <line x1={xX(x - len)} y1={yY(v - s * len)} x2={xX(x + len)} y2={yY(v + s * len)} stroke={color} strokeWidth={width} strokeDasharray="10 8" />;
  };
  // 4章の動く点
  const eqX = after("dbl") ? lerp(0.2, Math.log(6.5), 0.5 - 0.5 * Math.cos((t - at("dbl")) * 1.1)) : lerp(-0.6, 1.4, k("eq", 0.1, 0.95));
  const stretchB = after("stretch") ? lerp(2, E, k("stretch", 0.15, 0.85)) : 2;

  // ── 第5章：足し算の帯 ──
  const SERIES = [1, 1, 1 / 2, 1 / 6, 1 / 24, 1 / 120, 1 / 720];
  const SLAB = ["1", "1", "\\tfrac12", "\\tfrac16", "\\tfrac1{24}"];
  const SU = 420;
  const SX0 = 260;

  const L = (i: number) => lines[i]?.text ?? "";

  // 30人の輪
  const R30 = ring(960, 470, 300, 30);

  return (
    <AbsoluteFill style={{ backgroundColor: COL.bg }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* ── 導入：預金の棒 ── */}
        <g opacity={on("bank", "gift")}>
          <line x1={200} x2={1720} y1={900} y2={900} stroke={COL.faint} strokeWidth={2} />
          {BANK.map((b, i) => {
            const x = 330 + i * 300;
            const show = ramp(t, at(b.key, b.f ?? 0.1), 0.6);
            const top = bankY(lerp(100, b.v, i === 0 ? 1 : show));
            return (
              <g key={i} opacity={Math.min(1, show * 2)}>
                <rect x={x - 100} y={bankY(100)} width={200} height={900 - bankY(100)} fill={COL.faint} />
                {i > 0 ? <rect x={x - 100} y={top} width={200} height={bankY(100) - top} fill={COL.gold} /> : null}
              </g>
            );
          })}
          <line
            x1={200}
            x2={1720}
            y1={bankY(271.83)}
            y2={bankY(271.83)}
            stroke={COL.gold}
            strokeWidth={3}
            strokeDasharray="16 12"
            opacity={ramp(t, at("bankcap", 0.4), 0.6)}
          />
        </g>

        {/* ── 導入：30人のプレゼント交換 ── */}
        <g opacity={on("gift", "link") * (after("giftn") ? lerp(1, 0.35, ramp(t, at("giftn"), 0.6)) : 1)}>
          {R30.map((p, i) => {
            const q = R30[RING30[i]];
            const kk = k("gift37", 0.05 + (i / 30) * 0.5, 0.15 + (i / 30) * 0.5);
            return (
              <g key={i}>
                {kk > 0 ? (
                  <line x1={p.x} y1={p.y} x2={lerp(p.x, q.x, kk)} y2={lerp(p.y, q.y, kk)} stroke={COL.emerald} strokeOpacity={0.45} strokeWidth={2} />
                ) : null}
                <Person x={p.x} y={p.y} s={0.8} />
                <Gift x={lerp(p.x, q.x, kk)} y={lerp(p.y, q.y, kk) - 42} s={0.8} opacity={ramp(t, at("gift", 0.3), 0.6)} />
              </g>
            );
          })}
        </g>

        {/* ── 導入：問い（2つを並べる） ── */}
        <g opacity={on("q0", "name")}>
          {[1, 2, 3, 4].map((j) => (
            <rect key={j} x={300 + j * 80} y={560 - j * 50} width={56} height={j * 50 + 100} fill={COL.gold} opacity={0.85} />
          ))}
          {ring(1400, 470, 150, 12).map((p, i) => (
            <Person key={i} x={p.x} y={p.y} s={0.6} />
          ))}
        </g>

        {/* ── ネイピア数とは：円周率と e ── */}
        <g opacity={on("noshape", "c17")}>
          <circle cx={600} cy={470} r={190} fill="none" stroke={COL.faint} strokeWidth={4} />
          <line x1={410} x2={790} y1={470} y2={470} stroke={COL.faint} strokeWidth={3} />
        </g>
        {/* 時代の線 */}
        <g opacity={on("c17", "where")}>
          <line x1={260} x2={1660} y1={560} y2={560} stroke={COL.faint} strokeWidth={3} />
          {[-2000, -1000, 0, 1000, 2000].map((yr) => {
            const x = lerp(260, 1660, (yr + 2000) / 4000);
            return <line key={yr} x1={x} x2={x} y1={545} y2={575} stroke={COL.faint} strokeWidth={3} />;
          })}
          <circle cx={lerp(260, 1660, 0)} cy={560} r={14} fill={COL.fg} />
          <circle cx={lerp(260, 1660, 3650 / 4000)} cy={560} r={16} fill={COL.gold} opacity={ramp(t, at("c17", 0.3), 0.5)} />
        </g>

        {/* ── 第1章：回数を増やしたグラフ ── */}
        <g opacity={on("n124", "why1")}>
          <line x1={IG.x0} x2={IG.x1} y1={IG.y0} y2={IG.y0} stroke={COL.faint} strokeWidth={2} />
          <line x1={IG.x0} x2={IG.x0} y1={IG.y0} y2={IG.y1 - 20} stroke={COL.faint} strokeWidth={2} />
          {[2, 2.5, 3].map((v) =>
            v <= 2.78 ? <line key={v} x1={IG.x0 - 10} x2={IG.x0} y1={igy(v)} y2={igy(v)} stroke={COL.faint} strokeWidth={2} /> : null,
          )}
          <line x1={IG.x0} x2={IG.x1} y1={igy(E)} y2={igy(E)} stroke={COL.gold} strokeWidth={3} strokeDasharray="16 12" opacity={ramp(t, at("stop", 0.3), 0.6)} />
          <polyline
            points={INTEREST.filter((p) => t >= at(p.key, p.f))
              .map((p) => `${igx(p.n)},${igy(p.v)}`)
              .join(" ")}
            fill="none"
            stroke={COL.fg}
            strokeOpacity={0.5}
            strokeWidth={2}
          />
          {INTEREST.map((p, i) => (
            <circle key={i} cx={igx(p.n)} cy={igy(p.v)} r={11} fill={i >= 5 ? COL.gold : COL.fg} opacity={ramp(t, at(p.key, p.f), 0.35)} />
          ))}
        </g>

        {/* ── 第1章：1年の中の階段 ── */}
        <g opacity={on("why1", "euler")}>
          <line x1={SG.x0} x2={SG.x1 + 40} y1={SG.y0} y2={SG.y0} stroke={COL.faint} strokeWidth={2} />
          <line x1={SG.x0} x2={SG.x0} y1={SG.y0} y2={SG.y1 - 20} stroke={COL.faint} strokeWidth={2} />
          <line x1={SG.x0} x2={SG.x1 + 40} y1={sgy(E)} y2={sgy(E)} stroke={COL.gold} strokeWidth={2} strokeDasharray="12 10" opacity={0.6} />
          {stairN < 365 ? <Stairs n={stairN} x0={SG.x0} x1={SG.x1} y={sgy} color={COL.fg} width={4} /> : null}
          {stairN >= 2 && stairN < 365 ? (
            <Stairs n={stairN === 2 ? 1 : stairN === 4 ? 2 : 4} x0={SG.x0} x1={SG.x1} y={sgy} color={COL.faint} width={2} />
          ) : null}
          <g opacity={ramp(t, at("prop", 0.1), 0.8)}>
            <Curve f={(x) => Math.exp(x)} xa={0} xb={1} X={(x) => lerp(SG.x0, SG.x1, x)} Y={sgy} color={COL.gold} width={6} k={k("prop", 0.1, 0.9)} />
          </g>
          <circle cx={SG.x1} cy={sgy(E)} r={14} fill={COL.gold} opacity={ramp(t, at("limit"), 0.5)} />
        </g>

        {/* ── 第2章：2を何回かけたか ── */}
        <g opacity={on("count2", "log")}>
          <line x1={300} x2={1640} y1={640} y2={640} stroke={COL.faint} strokeWidth={3} />
          {Array.from({ length: 9 }, (_, j) => {
            const x = lerp(320, 1620, j / 8);
            const hl = (j === 3 || j === 5) && after("p8_32");
            const fin = j === 8 && after("mul", 0.55);
            return (
              <g key={j} opacity={ramp(t, at("count2", 0.15 + j * 0.06), 0.3)}>
                <line x1={x} x2={x} y1={625} y2={655} stroke={COL.faint} strokeWidth={3} />
                <circle cx={x} cy={640} r={hl || fin ? 13 : 7} fill={fin ? COL.gold : hl ? COL.emerald : COL.fg} />
              </g>
            );
          })}
          {/* 3回 + 5回 の矢印 */}
          <g opacity={ramp(t, at("mul", 0.25), 0.5)}>
            <path d={`M ${lerp(320, 1620, 0)} 700 Q ${lerp(320, 1620, 1.5 / 8)} 800 ${lerp(320, 1620, 3 / 8)} 700`} fill="none" stroke={COL.emerald} strokeWidth={4} />
            <path d={`M ${lerp(320, 1620, 3 / 8)} 700 Q ${lerp(320, 1620, 5.5 / 8)} 840 ${lerp(320, 1620, 8 / 8)} 700`} fill="none" stroke={COL.gold} strokeWidth={4} opacity={ramp(t, at("mul", 0.4), 0.5)} />
          </g>
        </g>

        {/* ── 第2章：ブリッグスとネイピア ── */}
        <g opacity={on("briggs", "whereE")}>
          <Person x={760} y={520} s={3.2} color={COL.fg} />
          <Person x={1160} y={520} s={3.2} color={COL.faint} opacity={ramp(t, at("briggs", 0.5), 0.6)} />
          <g opacity={ramp(t, at("silence", 0.2), 0.6)}>
            <circle cx={960} cy={330} r={60} fill="none" stroke={COL.faint} strokeWidth={4} />
            <path
              d={(() => {
                const a = -Math.PI / 2 + 2 * Math.PI * 0.25 * k("silence", 0.2, 1);
                return `M 960 330 L 960 270 A 60 60 0 0 1 ${960 + 60 * Math.cos(a)} ${330 + 60 * Math.sin(a)} Z`;
              })()}
              fill={COL.gold}
              opacity={0.7}
            />
          </g>
        </g>

        {/* ── 第2章：1000万分の1ずつ減らす ── */}
        <g opacity={on("napiertable", "noname")}>
          <line x1={360} x2={1560} y1={860} y2={860} stroke={COL.faint} strokeWidth={2} />
          <line x1={360} x2={360} y1={860} y2={220} stroke={COL.faint} strokeWidth={2} />
          <Curve
            f={(x) => Math.exp(-x)}
            xa={0}
            xb={1}
            X={(x) => lerp(360, 1500, x)}
            Y={(v) => lerp(860, 260, v)}
            color={COL.emerald}
            width={6}
            k={k("napiertable", 0.2, 1) * 0.5 + k("napier10m", 0, 0.6) * 0.5}
          />
          <line x1={360} x2={1560} y1={lerp(860, 260, 1 / E)} y2={lerp(860, 260, 1 / E)} stroke={COL.emerald} strokeWidth={2} strokeDasharray="12 10" opacity={ramp(t, at("napier10m", 0.6), 0.5)} />
          <circle cx={1500} cy={lerp(860, 260, 1 / E)} r={13} fill={COL.emerald} opacity={ramp(t, at("napier10m", 0.6), 0.5)} />
          <g opacity={ramp(t, at("hidden", 0.1), 0.8)}>
            <Curve f={(x) => Math.exp(x) / E} xa={0} xb={1} X={(x) => lerp(360, 1500, x)} Y={(v) => lerp(860, 260, v)} color={COL.gold} width={4} k={k("hidden", 0.1, 0.6)} dash="2 0" />
          </g>
        </g>

        {/* ── 第3章：人数ごとの確率 ── */}
        <g opacity={on("d2", "montmort")}>
          <line x1={300} x2={1640} y1={840} y2={840} stroke={COL.faint} strokeWidth={2} />
          <line x1={300} x2={1640} y1={840 - 0.36788 * 1000} y2={840 - 0.36788 * 1000} stroke={COL.gold} strokeWidth={3} strokeDasharray="16 12" opacity={ramp(t, at("d6", 0.3), 0.6)} />
          {[
            { p: 0.5, key: "d2" },
            { p: 1 / 3, key: "d3" },
            { p: 0.375, key: "d4" },
            { p: 44 / 120, key: "d5" },
            { p: 265 / 720, key: "d6", f: 0.05 },
            { p: 1854 / 5040, key: "d6", f: 0.45 },
            { p: 14833 / 40320, key: "d6", f: 0.55 },
            { p: 133496 / 362880, key: "d6", f: 0.65 },
            { p: 1334961 / 3628800, key: "d6", f: 0.75 },
          ].map((b, i) => {
            const x = 380 + i * 150;
            const s = ramp(t, at(b.key, b.f ?? 0.1), 0.5);
            const h = b.p * 1000 * s;
            return <rect key={i} x={x - 45} y={840 - h} width={90} height={h} fill={i < 5 ? COL.fg : COL.faint} opacity={0.85} />;
          })}
        </g>

        {/* ── 第3章：13枚のカード ── */}
        <g opacity={on("montmort", "why3")}>
          {CARDS13.map((v, i) => {
            const x = 240 + i * 120;
            const flip = ramp(t, at("treize", 0.05 + i * 0.065), 0.25);
            return (
              <g key={i}>
                <rect x={x - 46} y={430} width={92} height={130} rx={10} fill={flip > 0.5 ? COL.fg : COL.dim} stroke={COL.faint} strokeWidth={2} />
              </g>
            );
          })}
        </g>

        {/* ── 第3章：1人に注目 → 30回かける ── */}
        <g opacity={on("one", "approx")}>
          {R30.map((p, i) => (
            <Person key={i} x={p.x} y={p.y} s={0.8} color={i === 0 ? COL.gold : COL.faint} />
          ))}
          <Gift x={R30[0].x} y={R30[0].y + 60} s={1.3} color={COL.coral} opacity={ramp(t, at("one", 0.4), 0.5)} />
        </g>
        <g opacity={on("approx", "else37")}>
          <line x1={300} x2={1640} y1={820} y2={820} stroke={COL.faint} strokeWidth={2} />
          {Array.from({ length: 31 }, (_, j) => {
            const v = Math.pow(29 / 30, j);
            const x = lerp(340, 1600, j / 30);
            return (
              <rect
                key={j}
                x={x - 16}
                y={820 - v * 520}
                width={32}
                height={v * 520}
                fill={COL.emerald}
                opacity={0.8 * ramp(t, lerp(at("approx", 0.2), at("30x30", 0.9), j / 30), 0.2)}
              />
            );
          })}
          <g opacity={ramp(t, at("sameform", 0.1), 0.6)}>
            <Curve f={(x) => Math.exp(-x)} xa={0} xb={1} X={(x) => lerp(340, 1600, x)} Y={(v) => 820 - v * 520} color={COL.gold} width={4} k={k("sameform", 0.1, 0.8)} />
          </g>
        </g>

        {/* ── 第3章：10軒の部屋 ── */}
        <g opacity={on("rooms", "ch4")}>
          {[6, 3, 8, 5, 2, 9, 4, 10, 1, 7].map((score, i) => {
            const x = 260 + i * 156;
            const skip = i < 3;
            const chosen = i === 5;
            const seen = ramp(t, lerp(at("rooms", 0.15), at("rooms2", 0.6), i / 9), 0.3);
            const fill = skip && after("rooms", 0.5) ? COL.dim : chosen && after("rooms2", 0.6) ? COL.gold : COL.faint;
            return (
              <g key={i} opacity={seen}>
                <rect x={x - 58} y={440} width={116} height={150} rx={10} fill={fill} />
                <rect x={x - 58} y={600 - 0} width={116} height={10} rx={4} fill={COL.fg} opacity={0.25} />
                <rect x={x - 58} y={610 - score * 0} width={(116 * score) / 10} height={10} rx={4} fill={chosen ? COL.gold : COL.fg} opacity={0.8} />
              </g>
            );
          })}
        </g>

        {/* ── 第4章：指数のグラフ ── */}
        <g opacity={on("graph", "ruler")}>
          <line x1={XG.x0} x2={XG.x1} y1={yY(0)} y2={yY(0)} stroke={COL.faint} strokeWidth={2} />
          <line x1={xX(0)} x2={xX(0)} y1={yY(0)} y2={XG.y1} stroke={COL.faint} strokeWidth={2} />
          <g opacity={after("stretch") ? 0 : 1}>
            <Curve f={(x) => Math.pow(2, x)} xa={-1} xb={2} X={xX} Y={yY} color={COL.emerald} width={4} k={k("curve2", 0.1, 0.9)} ymax={8} />
            <g opacity={ramp(t, at("s3"), 0.5) * (after("se") ? 0.35 : 1)}>
              <Curve f={(x) => Math.pow(3, x)} xa={-1} xb={2} X={xX} Y={yY} color={COL.coral} width={4} ymax={8} />
            </g>
          </g>
          <g opacity={ramp(t, at("slope"), 0.5) * (1 - ramp(t, at("s3"), 0.4))}>{tangent(2, 1.2, 0.7, COL.emerald)}</g>
          <g opacity={ramp(t, at("s3"), 0.5) * (1 - ramp(t, at("se"), 0.4))}>{tangent(3, 1.2, 0.5, COL.coral)}</g>
          <g opacity={ramp(t, at("se", 0.2), 0.6)}>
            <Curve f={(x) => Math.exp(x)} xa={-1} xb={2} X={xX} Y={yY} color={COL.gold} width={6} k={k("se", 0.2, 0.9)} ymax={8} />
          </g>
          {/* 高さと傾き（e の曲線の上を動く点） */}
          <g opacity={ramp(t, at("eq"), 0.5) * (after("stretch") ? 0 : 1)}>
            {(() => {
              const v = Math.exp(eqX);
              return (
                <>
                  <line x1={xX(eqX)} x2={xX(eqX)} y1={yY(0)} y2={yY(v)} stroke={COL.gold} strokeWidth={4} opacity={0.6} />
                  <line x1={xX(eqX - 1)} y1={yY(0)} x2={xX(eqX)} y2={yY(v)} stroke={COL.fg} strokeWidth={3} strokeDasharray="10 8" />
                  <line x1={xX(eqX - 1)} y1={yY(0)} x2={xX(eqX)} y2={yY(0)} stroke={COL.fg} strokeWidth={3} />
                  <circle cx={xX(eqX)} cy={yY(v)} r={12} fill={COL.gold} />
                </>
              );
            })()}
          </g>
          {/* 2倍の曲線を横にのばして e の曲線に重ねる */}
          <g opacity={after("stretch") ? 1 : 0}>
            <Curve f={(x) => Math.pow(stretchB, x)} xa={-1} xb={2} X={xX} Y={yY} color={stretchB > 2.7 ? COL.gold : COL.emerald} width={5} ymax={8} />
          </g>
        </g>

        {/* ── 第4章：コーヒー・炭素・細菌 ── */}
        {[
          { key: "coffee", f: (x: number) => Math.exp(-1.6 * x), color: COL.emerald, cx: 360 },
          { key: "carbon", f: (x: number) => Math.exp(-0.9 * x), color: COL.emerald, cx: 960 },
          { key: "bact", f: (x: number) => Math.exp(1.6 * x) / Math.exp(1.6), color: COL.gold, cx: 1560 },
        ].map((p, i) => (
          <g key={i} opacity={on(p.key, "backbank") * (after("allE") ? 1 : 1)}>
            <line x1={p.cx - 230} x2={p.cx + 230} y1={760} y2={760} stroke={COL.faint} strokeWidth={2} />
            <line x1={p.cx - 230} x2={p.cx - 230} y1={760} y2={380} stroke={COL.faint} strokeWidth={2} />
            <Curve
              f={p.f}
              xa={0}
              xb={1}
              X={(x) => lerp(p.cx - 230, p.cx + 220, x)}
              Y={(v) => lerp(760, 400, v)}
              color={after("allE") ? COL.gold : p.color}
              width={6}
              k={k(p.key, 0.1, 0.9)}
            />
          </g>
        ))}

        {/* ── 第4章：利息とプレゼント交換に戻る ── */}
        <g opacity={on("backbank", "backgift")}>
          <line x1={SG.x0} x2={SG.x1 + 40} y1={SG.y0} y2={SG.y0} stroke={COL.faint} strokeWidth={2} />
          <Stairs n={after("backbank", 0.5) ? 24 : 6} x0={SG.x0} x1={SG.x1} y={sgy} color={COL.fg} width={3} />
          <Curve f={(x) => Math.exp(x)} xa={0} xb={1} X={(x) => lerp(SG.x0, SG.x1, x)} Y={sgy} color={COL.gold} width={6} />
        </g>
        <g opacity={on("backgift", "ch5")}>
          <line x1={SG.x0} x2={SG.x1 + 40} y1={860} y2={860} stroke={COL.faint} strokeWidth={2} />
          <Stairs n={after("backgift", 0.5) ? 30 : 6} x0={SG.x0} x1={SG.x1} y={(v) => lerp(860, 260, v)} color={COL.fg} width={3} down />
          <Curve f={(x) => Math.exp(-x)} xa={0} xb={1} X={(x) => lerp(SG.x0, SG.x1, x)} Y={(v) => lerp(860, 260, v)} color={COL.emerald} width={6} />
        </g>

        {/* ── 第5章：足し算の帯 ── */}
        <g opacity={on("series", "irr1737")}>
          <line x1={SX0 + E * SU} x2={SX0 + E * SU} y1={330} y2={640} stroke={COL.gold} strokeWidth={3} strokeDasharray="12 10" />
          {SERIES.map((v, i) => {
            let x = SX0;
            for (let j = 0; j < i; j++) x += SERIES[j] * SU;
            const show = ramp(t, at("series", 0.05 + Math.min(i, 5) * 0.17), 0.35);
            return (
              <rect
                key={i}
                x={x + 2}
                y={450}
                width={Math.max(1, v * SU - 4)}
                height={90}
                fill={i % 2 === 0 ? COL.gold : COL.fg}
                opacity={(i % 2 === 0 ? 0.85 : 0.6) * show}
              />
            );
          })}
        </g>

        {/* ── 第5章：看板 ── */}
        <g opacity={on("billboard", "prime")}>
          <rect x={360} y={300} width={1200} height={320} rx={8} fill={COL.fg} opacity={0.92} />
          <rect x={940} y={620} width={40} height={260} fill={COL.faint} />
        </g>

        {/* ── まとめ：4つの場面 ── */}
        <g opacity={on("sum", "taught")}>
          <g opacity={ramp(t, at("sum", 0.0), 0.5)}>
            <Stairs n={6} x0={380} x1={720} y={(v) => lerp(400, 180, (v - 1) / 1.8)} color={COL.fg} width={2} />
            <Curve f={(x) => Math.exp(x)} xa={0} xb={1} X={(x) => lerp(380, 720, x)} Y={(v) => lerp(400, 180, (v - 1) / 1.8)} color={COL.gold} width={4} />
          </g>
          <g opacity={ramp(t, at("sum", 0.25), 0.5)}>
            <line x1={1200} x2={1560} y1={300} y2={300} stroke={COL.faint} strokeWidth={2} />
            {Array.from({ length: 9 }, (_, j) => (
              <circle key={j} cx={lerp(1200, 1560, j / 8)} cy={300} r={j === 8 ? 9 : 5} fill={j === 8 ? COL.gold : COL.fg} />
            ))}
            <path d={`M 1200 320 Q ${lerp(1200, 1560, 1.5 / 8)} 370 ${lerp(1200, 1560, 3 / 8)} 320 Q ${lerp(1200, 1560, 5.5 / 8)} 390 1560 320`} fill="none" stroke={COL.gold} strokeWidth={3} />
          </g>
          <g opacity={ramp(t, at("sum", 0.5), 0.5)}>
            {ring(550, 760, 110, 12).map((p, i) => (
              <Person key={i} x={p.x} y={p.y} s={0.5} />
            ))}
          </g>
          <g opacity={ramp(t, at("sum", 0.75), 0.5)}>
            <line x1={1200} x2={1560} y1={880} y2={880} stroke={COL.faint} strokeWidth={2} />
            <Curve f={(x) => Math.exp(-1.6 * x)} xa={0} xb={1} X={(x) => lerp(1200, 1560, x)} Y={(v) => lerp(880, 660, v)} color={COL.emerald} width={4} />
          </g>
          <circle cx={960} cy={540} r={70} fill="none" stroke={COL.gold} strokeWidth={4} opacity={ramp(t, at("same"), 0.6) * (0.6 + 0.4 * Math.sin(t * 2))} />
        </g>
      </svg>

      {/* ── 章の見出し（左上） ── */}
      {chapters.map((c, ci) => {
        const next = chapters[ci + 1]?.i ?? n;
        return (
          <Cap key={c.i} x={80} y={50} size={30} color={COL.gold} align="left" opacity={on(c.i, next) * 0.9}>
            {c.title}
          </Cap>
        );
      })}

      {/* ── 導入：預金 ── */}
      {BANK.map((b, i) => {
        const x = 330 + i * 300;
        const show = ramp(t, at(b.key, b.f ?? 0.1), 0.6);
        return (
          <React.Fragment key={i}>
            <Cap x={x} y={i === 0 ? bankY(b.v) - 70 : bankY(b.v) + 12} size={38} color={i === 0 ? COL.fg : COL.bg} weight={700} width={300} opacity={on("bank", "gift") * show}>
              {`${Math.floor(b.v)}万円`}
            </Cap>
            <Cap x={x} y={920} size={32} width={300} opacity={on("bank", "gift") * show}>
              {b.label}
            </Cap>
          </React.Fragment>
        );
      })}
      <Cap x={210} y={bankY(271.83) - 64} size={36} color={COL.gold} align="left" width={600} opacity={on("bankcap", "gift", 0.4)}>
        272万円には届かない
      </Cap>
      <Cap y={160} size={44} opacity={on("bank", "bank2")}>
        100万円　1年で100%の利息
      </Cap>
      <Cap y={160} size={44} opacity={on("bank2", "gift")}>
        利息を細かく分けてつけると？
      </Cap>

      {/* ── 導入：プレゼント交換 ── */}
      <Cap y={60} size={44} opacity={on("gift", "gift37")}>
        30人でプレゼント交換
      </Cap>
      <Cap y={60} size={40} opacity={on("gift37", "link")}>
        全員が、自分以外のプレゼントを受け取る確率
      </Cap>
      <Cap y={420} size={110} color={COL.gold} weight={700} opacity={on("gift37", "giftn", 0.7)}>
        約37%
      </Cap>
      {[
        { s: "10人", p: "36.79%" },
        { s: "30人", p: "36.79%" },
        { s: "1000人", p: "36.79%" },
      ].map((r, j) => (
        <Cap key={j} y={300 + j * 150} size={64} opacity={on("giftn", "link") * ramp(t, at("giftn", 0.1 + j * 0.25), 0.4)}>
          {r.s}　<span style={{ color: COL.gold }}>{r.p}</span>
        </Cap>
      ))}
      <Cap y={420} size={96} opacity={on("link", "q0")}>
        <span style={{ color: COL.emerald }}>37%</span>
        <span style={{ fontSize: 80 }}> ＝ 1 ÷ </span>
        <span style={{ color: COL.gold }}>
          <Tex src="2.718\ldots" />
        </span>
      </Cap>
      <Cap x={540} y={720} size={48} color={COL.gold} width={600} opacity={on("q0", "name")}>
        <Tex src="2.718\ldots" />倍
      </Cap>
      <Cap x={1400} y={720} size={48} color={COL.emerald} width={600} opacity={on("q0", "name")}>
        約37%
      </Cap>
      <Cap y={880} size={54} opacity={on("q", "name")}>
        なぜ、同じ数が現れるのか
      </Cap>

      {/* ── ネイピア数とは ── */}
      <Cap y={150} size={220} color={COL.gold} weight={700} opacity={on("name", "noshape")}>
        <Tex src="e" />
      </Cap>
      <Cap y={540} size={64} opacity={on("name", "noshape")}>
        ネイピア数
      </Cap>
      <Cap y={660} size={56} color={COL.fg} opacity={on("irr", "noshape")}>
        <Tex src={`${E_DIGITS.slice(0, 32)}\\ldots`} />
      </Cap>
      <Cap x={600} y={400} size={120} color={COL.faint} width={400} opacity={on("noshape", "c17")}>
        <Tex src="\pi" />
      </Cap>
      <Cap x={1300} y={330} size={200} color={COL.gold} width={400} opacity={on("noshape", "c17")}>
        <Tex src="e" />
      </Cap>
      <Cap x={1300} y={640} size={44} width={500} opacity={on("noshape", "c17")}>
        形が見えない
      </Cap>
      <Cap x={600} y={720} size={40} width={600} opacity={on("pi4000", "c17")}>
        4000年前から、円の中に
      </Cap>
      {[-2000, -1000, 0, 1000, 2000].map((yr) => (
        <Cap key={yr} x={lerp(260, 1660, (yr + 2000) / 4000)} y={600} size={30} color={COL.faint} width={300} opacity={on("c17", "where")}>
          {yr === 2000 ? "いま" : `${(2000 - yr) / 1000 * 1000}年前`}
        </Cap>
      ))}
      <Cap x={lerp(260, 1660, 0)} y={430} size={64} width={300} opacity={on("c17", "where")}>
        <Tex src="\pi" />
      </Cap>
      <Cap x={lerp(260, 1660, 3650 / 4000)} y={430} size={64} color={COL.gold} width={300} opacity={on("c17", "where", 0.3)}>
        <Tex src="e" />
      </Cap>
      <Cap x={lerp(260, 1660, 3650 / 4000)} y={680} size={36} color={COL.gold} width={400} opacity={on("c17", "where", 0.3)}>
        17世紀
      </Cap>
      <Cap y={820} size={44} opacity={on("napiername", "where")}>
        ジョン・ネイピア（1550–1617）
      </Cap>
      <Cap y={460} size={56} opacity={on("where", "ch1")}>
        どこから現れたのか
      </Cap>

      {/* ── 第1章 ── */}
      <Cap y={440} size={52} opacity={on("ch1", "bernoulli")}>
        年100%の利息を、細かく分けると
      </Cap>
      <Cap y={420} size={52} opacity={on("bernoulli", "n124")}>
        1683年　ヤコブ・ベルヌーイ
      </Cap>
      <Cap y={560} size={44} color={COL.faint} opacity={on("bq", "n124")}>
        回数を増やすと、どこまで増えるのか
      </Cap>
      {INTEREST.map((p, i) => (
        <React.Fragment key={i}>
          <Cap x={igx(p.n) + [-70, 90, -90, 90, 0, 0, -40][i]} y={igy(p.v) + [-40, -30, -40, 0, -70, 22, -70][i]} size={34} color={i >= 5 ? COL.gold : COL.fg} width={300} opacity={on("n124", "why1") * ramp(t, at(p.key, p.f), 0.35)}>
            {`${p.s}倍`}
          </Cap>
          <Cap x={igx(p.n)} y={IG.y0 + 14} size={26} color={COL.faint} width={240} opacity={on("n124", "why1") * ramp(t, at(p.key, p.f), 0.35)}>
            {INAME[i]}
          </Cap>
        </React.Fragment>
      ))}
      <Cap x={IG.x0 - 20} y={igy(2) - 22} size={30} color={COL.faint} align="right" width={120} opacity={on("n124", "why1")}>
        2
      </Cap>
      <Cap x={IG.x0 - 20} y={igy(2.5) - 22} size={30} color={COL.faint} align="right" width={120} opacity={on("n124", "why1")}>
        2.5
      </Cap>
      <Cap x={IG.x0 + 30} y={igy(E) - 64} size={40} color={COL.gold} align="left" width={500} opacity={on("stop", "why1", 0.3)}>
        <Tex src="2.71828\ldots" />
      </Cap>
      <Cap y={940} size={44} opacity={on("between", "why1")}>
        2 ＜ 行き着く先 ＜ 3
      </Cap>
      <Cap y={110} size={44} opacity={on("why1", "euler")}>
        1年のあいだのお金の増え方
      </Cap>
      <Cap x={SG.x0 + 40} y={sgy(1) - 70} size={32} color={COL.faint} align="left" width={500} opacity={on("why1", "euler")}>
        100万円
      </Cap>
      {[
        { s: "1回", key: "why1" },
        { s: "2回", key: "half" },
        { s: "4回", key: "small" },
        { s: "12回", key: "smooth" },
      ].map((r, j, arr) => (
        <Cap key={j} x={SG.x1 + 60} y={sgy(1.6) - 30} size={48} align="left" width={400} opacity={on(r.key, arr[j + 1]?.key ?? "prop")}>
          {r.s}
        </Cap>
      ))}
      <Cap x={SG.x1 + 60} y={sgy(1.6) - 30} size={44} color={COL.gold} align="left" width={400} opacity={on("prop", "euler")}>
        一瞬ごと
      </Cap>
      <Cap y={950} size={40} opacity={on("half", "smooth")}>
        回数 ×2 → 1回の利息 ÷2
      </Cap>
      <Cap y={950} size={40} color={COL.gold} opacity={on("prop", "limit")}>
        今あるお金に比例して増える
      </Cap>
      <Cap x={SG.x1 + 20} y={sgy(E) - 120} size={60} color={COL.gold} align="left" width={500} opacity={on("limit", "euler")}>
        <Tex src="2.71828\ldots" />
      </Cap>
      <Cap y={170} size={220} color={COL.gold} weight={700} opacity={on("euler", "ch2")}>
        <Tex src="e" />
      </Cap>
      <Cap y={560} size={48} opacity={on("euler", "euler23")}>
        1730年ごろ　レオンハルト・オイラー
      </Cap>
      <Cap y={580} size={44} opacity={on("euler23", "whye")}>
        1748年　小数23桁まで
      </Cap>
      <Cap y={690} size={46} color={COL.gold} opacity={on("euler23", "whye")}>
        <Tex src={E_DIGITS.slice(0, 25)} />
      </Cap>
      <Cap y={600} size={48} opacity={on("whye", "ch2")}>
        なぜ「e」なのか
      </Cap>
      <Cap y={720} size={40} color={COL.faint} opacity={on("noreason", "ch2")}>
        本人は、理由を書き残していない
      </Cap>

      {/* ── 第2章 ── */}
      <Cap y={440} size={52} opacity={on("ch2", "astro")}>
        ネイピアは、何をしたのか
      </Cap>
      <Cap y={300} size={60} color={COL.faint} opacity={on("astro", "napier")}>
        <Tex src="38429.17 \times 71882.06 \times 30941.88" />
      </Cap>
      <Cap y={460} size={50} opacity={on("days", "napier")}>
        1つの計算に、何日も
      </Cap>
      <Cap y={420} size={52} opacity={on("napier", "count2")}>
        スコットランド　ジョン・ネイピア
      </Cap>
      <Cap y={560} size={100} color={COL.gold} opacity={on("idea", "count2")}>
        ×　→　＋
      </Cap>
      {Array.from({ length: 9 }, (_, j) => (
        <React.Fragment key={j}>
          <Cap x={lerp(320, 1620, j / 8)} y={520} size={44} width={200} color={j === 8 && after("mul", 0.55) ? COL.gold : (j === 3 || j === 5) && after("p8_32") ? COL.emerald : COL.fg} opacity={on("count2", "log") * ramp(t, at("count2", 0.15 + j * 0.06), 0.3)}>
            {`${Math.pow(2, j)}`}
          </Cap>
          <Cap x={lerp(320, 1620, j / 8)} y={668} size={30} width={200} color={COL.faint} opacity={on("count2", "log") * ramp(t, at("count2", 0.15 + j * 0.06), 0.3)}>
            {`${j}回`}
          </Cap>
        </React.Fragment>
      ))}
      <Cap y={260} size={48} opacity={on("count2", "p8_32")}>
        2を何回かけたか
      </Cap>
      <Cap y={260} size={56} opacity={on("p8_32", "addition")}>
        <span style={{ color: COL.emerald }}>8</span> ＝ 2×2×2　　<span style={{ color: COL.emerald }}>32</span> ＝ 2×2×2×2×2
      </Cap>
      <Cap y={830} size={56} opacity={on("mul", "log", 0.25)}>
        8 × 32 → 3回 ＋ 5回 ＝ 8回 → <span style={{ color: COL.gold }}>256</span>
      </Cap>
      <Cap y={260} size={56} color={COL.gold} opacity={on("addition", "log")}>
        かけ算　→　回数の足し算
      </Cap>
      <Cap y={440} size={80} color={COL.gold} weight={700} opacity={on("log", "20y")}>
        対数
      </Cap>
      <Cap y={590} size={44} opacity={on("log", "20y")}>
        何回かけたか、を表す数
      </Cap>
      <Cap y={460} size={52} opacity={on("20y", "1614")}>
        およそ20年
      </Cap>
      <Cap y={460} size={52} opacity={on("1614", "briggs")}>
        1614年　対数の表
      </Cap>
      <Cap x={760} y={720} size={36} width={500} opacity={on("briggs", "whereE")}>
        ネイピア
      </Cap>
      <Cap x={1160} y={720} size={36} width={500} opacity={on("briggs", "whereE", 0.5)}>
        ヘンリー・ブリッグス
      </Cap>
      <Cap y={860} size={44} color={COL.gold} opacity={on("silence", "whereE", 0.2)}>
        15分近く、ひと言も話さずに
      </Cap>
      <Cap y={460} size={56} opacity={on("whereE", "napiertable")}>
        では、eはどこに？
      </Cap>
      <Cap x={1560} y={200} size={44} align="right" width={900} opacity={on("napiertable", "same37")}>
        1000万分の1ずつ減らす
      </Cap>
      <Cap x={1560} y={lerp(860, 260, 1 / E) + 40} size={52} color={COL.emerald} align="right" width={700} opacity={on("napier10m", "same37", 0.6)}>
        <Tex src="0.3678\ldots" />
      </Cap>
      <Cap x={1560} y={lerp(860, 260, 1 / E) + 40} size={52} color={COL.emerald} align="right" width={900} opacity={on("same37", "hidden")}>
        <Tex src="0.3678\ldots" />　＝　約37%
      </Cap>
      <Cap x={1560} y={110} size={44} align="right" width={1100} opacity={on("hidden", "noname")}>
        <span style={{ color: COL.gold }}>増やす（利息）</span>　と　<span style={{ color: COL.emerald }}>減らす（ネイピアの表）</span>
      </Cap>
      <Cap y={460} size={48} opacity={on("noname", "ch3")}>
        ネイピアは、この数に名前をつけなかった
      </Cap>

      {/* ── 第3章 ── */}
      <Cap y={460} size={56} opacity={on("ch3", "d2")}>
        プレゼント交換
      </Cap>
      {[
        { s: "\\tfrac{1}{2}", p: "50%", key: "d2", n: "2人" },
        { s: "\\tfrac{2}{6}", p: "33.3%", key: "d3", n: "3人" },
        { s: "\\tfrac{9}{24}", p: "37.5%", key: "d4", n: "4人" },
        { s: "\\tfrac{44}{120}", p: "36.7%", key: "d5", n: "5人" },
        { s: "\\tfrac{265}{720}", p: "36.8%", key: "d6", n: "6人" },
      ].map((r, i) => {
        const x = 380 + i * 150;
        const op = on("d2", "montmort") * ramp(t, at(r.key, 0.1), 0.5);
        const ps = [0.5, 1 / 3, 0.375, 44 / 120, 265 / 720][i];
        return (
          <React.Fragment key={i}>
            <Cap x={x} y={840 - ps * 1000 - 150} size={40} width={200} opacity={op}>
              <Tex src={r.s} />
            </Cap>
            <Cap x={x} y={840 - ps * 1000 - 52} size={28} color={COL.faint} width={200} opacity={op}>
              {r.p}
            </Cap>
            <Cap x={x} y={858} size={30} width={200} opacity={op}>
              {r.n}
            </Cap>
          </React.Fragment>
        );
      })}
      {["7人", "8人", "9人", "10人"].map((s, j) => (
        <Cap key={j} x={380 + (j + 5) * 150} y={858} size={30} color={COL.faint} width={200} opacity={on("d2", "montmort") * ramp(t, at("d6", 0.45 + j * 0.1), 0.5)}>
          {s}
        </Cap>
      ))}
      <Cap x={1640} y={840 - 0.36788 * 1000 - 70} size={40} color={COL.gold} align="right" width={500} opacity={on("d6", "montmort", 0.3)}>
        36.8%
      </Cap>
      <Cap y={90} size={40} opacity={on("small_n", "montmort")}>
        全員が、自分以外のプレゼントを受け取る確率
      </Cap>
      <Cap y={200} size={50} opacity={on("montmort", "why3")}>
        1708年ごろ　ピエール・レモン・ド・モンモール
      </Cap>
      {CARDS13.map((v, i) => {
        const x = 240 + i * 120;
        const flip = ramp(t, at("treize", 0.05 + i * 0.065), 0.25);
        return (
          <React.Fragment key={i}>
            <Cap x={x} y={350} size={34} color={COL.faint} width={120} opacity={on("treize", "why3") * flip}>
              {`${i + 1}`}
            </Cap>
            <Cap x={x} y={462} size={52} color={COL.bg} width={120} weight={700} opacity={on("montmort", "why3") * (flip > 0.5 ? 1 : 0)}>
              {`${v}`}
            </Cap>
          </React.Fragment>
        );
      })}
      <Cap y={640} size={40} color={COL.faint} opacity={on("treize", "why3", 0.3)}>
        数えた数と、めくったカードがそろうか
      </Cap>
      <Cap y={760} size={60} color={COL.emerald} opacity={on("treize37", "why3")}>
        一度もそろわない確率　約37%
      </Cap>
      <Cap y={60} size={48} opacity={on("why3", "one")}>
        なぜ、人数によらないのか
      </Cap>
      <Cap y={420} size={80} color={COL.coral} opacity={on("one", "miss", 0.4)}>
        <Tex src="\tfrac{1}{30}" />
      </Cap>
      <Cap y={420} size={64} color={COL.emerald} opacity={on("miss", "approx")}>
        <Tex src="1 - \tfrac{1}{30}" />
      </Cap>
      <Cap y={140} size={44} opacity={on("approx", "to1e")}>
        30回かけると…
      </Cap>
      <Cap x={1600} y={820 - Math.pow(29 / 30, 30) * 520 - 80} size={44} color={COL.emerald} align="right" width={500} opacity={on("30x30", "else37", 0.9)}>
        約0.36
      </Cap>
      <Cap y={900} size={44} color={COL.gold} opacity={on("sameform", "to1e")}>
        ネイピアの表と同じ形
      </Cap>
      <Cap y={140} size={60} color={COL.emerald} opacity={on("to1e", "else37")}>
        → 1 ÷ <Tex src="e" /> ＝ <Tex src="0.3678\ldots" />
      </Cap>
      <Cap y={400} size={110} color={COL.emerald} weight={700} opacity={on("else37", "rooms")}>
        約37%
      </Cap>
      <Cap y={260} size={48} opacity={on("rooms", "ch4")}>
        10軒の部屋から1つを選ぶ
      </Cap>
      <Cap x={260 + 156} y={640} size={36} color={COL.faint} width={500} opacity={on("rooms", "ch4", 0.5)}>
        最初の3軒は見送る
      </Cap>
      <Cap x={260 + 5 * 156} y={640} size={36} color={COL.gold} width={500} opacity={on("rooms2", "ch4", 0.6)}>
        それまでより良い
      </Cap>
      <Cap y={800} size={48} color={COL.gold} opacity={on("rooms37", "ch4")}>
        見送る割合 約37%　／　うまくいく確率 約37%
      </Cap>

      {/* ── 第4章 ── */}
      <Cap y={420} size={56} opacity={on("ch4", "key")}>
        なぜ、同じ数が現れるのか
      </Cap>
      <Cap y={420} size={68} color={COL.gold} weight={700} opacity={on("key", "graph")}>
        今の量に比例して変わる
      </Cap>
      <Cap y={600} size={44} color={COL.gold} opacity={on("k_bank", "graph")}>
        利息：今あるお金に比例して増える
      </Cap>
      <Cap y={700} size={44} color={COL.emerald} opacity={on("k_gift", "graph")}>
        くじ：今の確率に比例して減る
      </Cap>
      <Cap x={1340} y={200} size={44} color={COL.emerald} align="left" width={560} opacity={on("curve2", "s3")}>
        1年ごとに2倍
      </Cap>
      <Cap x={1340} y={300} size={40} align="left" width={560} opacity={on("slope", "s3")}>
        傾き ＝ 増える速さ
      </Cap>
      <Cap x={1340} y={420} size={44} color={COL.emerald} align="left" width={560} opacity={on("s2", "ruler")}>
        2倍：速さ ＝ 量 × 0.69
      </Cap>
      <Cap x={1340} y={500} size={44} color={COL.coral} align="left" width={560} opacity={on("s3", "ruler")}>
        3倍：速さ ＝ 量 × 1.1
      </Cap>
      <Cap x={1340} y={600} size={44} align="left" width={560} opacity={on("sq", "se")}>
        速さ ＝ 量 × 1 になるのは？
      </Cap>
      <Cap x={1340} y={600} size={52} color={COL.gold} align="left" width={560} opacity={on("se", "ruler", 0.2)}>
        <Tex src="e" />倍：速さ ＝ 量 × 1
      </Cap>
      <Cap x={1340} y={720} size={40} align="left" width={560} opacity={on("eq", "stretch")}>
        高さ ＝ 傾き
      </Cap>
      <Cap x={1340} y={800} size={40} color={COL.gold} align="left" width={560} opacity={on("self", "stretch")}>
        自分と同じ速さで増える
      </Cap>
      <Cap x={1340} y={720} size={40} align="left" width={560} opacity={on("stretch", "ruler")}>
        のばす・縮める → 同じ形
      </Cap>
      <Cap y={460} size={64} color={COL.gold} opacity={on("ruler", "coffee")}>
        増え方・減り方の物差し
      </Cap>
      {[
        { key: "coffee", s: "コーヒーと部屋の温度の差", cx: 360 },
        { key: "carbon", s: "放射性の炭素", cx: 960 },
        { key: "bact", s: "細菌の数", cx: 1560 },
      ].map((p, i) => (
        <Cap key={i} x={p.cx} y={800} size={36} width={560} color={after("allE") ? COL.gold : i === 2 ? COL.gold : COL.emerald} opacity={on(p.key, "backbank")}>
          {p.s}
        </Cap>
      ))}
      <Cap y={240} size={48} color={COL.gold} opacity={on("allE", "backbank")}>
        どれも <Tex src="e" /> の曲線
      </Cap>
      <Cap y={940} size={44} opacity={on("backbank", "backgift")}>
        利息：細かく分けるほど、<span style={{ color: COL.gold }}>e の曲線</span>に近づく
      </Cap>
      <Cap y={940} size={44} opacity={on("backgift", "ch5")}>
        プレゼント交換：<span style={{ color: COL.emerald }}>減っていく曲線</span>の上
      </Cap>

      {/* ── 第5章 ── */}
      <Cap y={460} size={56} opacity={on("ch5", "series")}>
        <Tex src="e" /> のもう1つの顔
      </Cap>
      {SLAB.map((s, i) => {
        let x = SX0;
        for (let j = 0; j < i; j++) x += SERIES[j] * SU;
        return (
          <Cap key={i} x={x + (SERIES[i] * SU) / 2} y={560} size={i < 2 ? 40 : 34} width={220} opacity={on("series", "irr1737") * ramp(t, at("series", 0.05 + i * 0.17), 0.35)}>
            <Tex src={s} />
          </Cap>
        );
      })}
      <Cap x={SX0 + E * SU} y={260} size={44} color={COL.gold} width={400} opacity={on("series", "irr1737")}>
        <Tex src="e" />
      </Cap>
      <Cap y={220} size={44} opacity={on("fact", "partial")}>
        1,　1×2,　1×2×3,　1×2×3×4
      </Cap>
      <Cap y={680} size={48} opacity={on("partial", "irr1737")}>
        2　→　2.5　→　2.667　→　2.708　→　2.717
      </Cap>
      <Cap y={790} size={48} color={COL.gold} opacity={on("ten", "irr1737")}>
        10個で　<Tex src="2.718281\ldots" />
      </Cap>
      <Cap y={220} size={40} color={COL.faint} opacity={on("expand", "irr1737")}>
        利息の計算をばらすと、この足し算になる
      </Cap>
      <Cap y={400} size={52} opacity={on("irr1737", "hermite")}>
        1737年　オイラー
      </Cap>
      <Cap y={520} size={44} opacity={on("irr1737", "hermite", 0.3)}>
        分数では表せない
      </Cap>
      <Cap y={400} size={52} opacity={on("hermite", "billboard")}>
        1873年　シャルル・エルミート
      </Cap>
      <Cap y={540} size={48} color={COL.gold} opacity={on("trans", "billboard")}>
        整数を使ったどんな方程式の答えにもならない
      </Cap>
      <Cap y={180} size={44} opacity={on("billboard", "prime")}>
        2004年　アメリカの高速道路のそば
      </Cap>
      <Cap y={380} size={50} color={COL.bg} weight={700} opacity={on("billboard", "prime", 0.4)}>
        {"{first 10-digit prime found in\nconsecutive digits of e}.com"}
      </Cap>
      <Cap y={910} size={40} opacity={on("bbtext", "prime")}>
        eの数字の中で、最初に現れる10桁の素数
      </Cap>
      {/* e の数字（小数110桁）と、99桁目からの素数 */}
      {(() => {
        const ds = E_DIGITS.slice(2, 112);
        const rows = [ds.slice(0, 55), ds.slice(55, 110)];
        return rows.map((r, ri) => (
          <div
            key={ri}
            style={{
              position: "absolute",
              left: 0,
              width: LW,
              top: 380 + ri * 90,
              textAlign: "center",
              fontFamily: "KaTeX_Main",
              fontSize: 46,
              letterSpacing: "0.06em",
              color: COL.faint,
              opacity: on("prime", "google"),
            }}
          >
            {ri === 0 ? <span style={{ color: COL.fg }}>2.</span> : null}
            {r.split("").map((c, ci) => {
              const pos = ri * 55 + ci; // 小数第 pos+1 位
              const hit = pos >= 98 && pos < 108;
              return (
                <span key={ci} style={{ color: hit ? COL.gold : undefined, fontWeight: hit ? 700 : 400 }}>
                  {c}
                </span>
              );
            })}
          </div>
        ));
      })()}
      <Cap y={650} size={72} color={COL.gold} opacity={on("prime", "google", 0.5)}>
        7427466391
      </Cap>
      <Cap y={460} size={52} opacity={on("google", "ipo0")}>
        Google の採用ページ
      </Cap>
      <Cap y={340} size={48} opacity={on("ipo0", "sum")}>
        2004年　Googleの株式公開
      </Cap>
      <Cap y={480} size={96} color={COL.gold} weight={700} opacity={on("ipo", "sum", 0.4)}>
        $2,718,281,828
      </Cap>
      <Cap y={640} size={44} color={COL.faint} opacity={on("ipo", "sum", 0.6)}>
        <Tex src="e = 2.718281828\ldots" />
      </Cap>

      {/* ── まとめ ── */}
      <Cap x={550} y={430} size={30} color={COL.faint} width={500} opacity={on("sum", "taught")}>
        利息
      </Cap>
      <Cap x={1380} y={430} size={30} color={COL.faint} width={500} opacity={on("sum", "taught", 0.25)}>
        かけ算を足し算に
      </Cap>
      <Cap x={550} y={920} size={30} color={COL.faint} width={500} opacity={on("sum", "taught", 0.5)}>
        プレゼント交換
      </Cap>
      <Cap x={1380} y={920} size={30} color={COL.faint} width={500} opacity={on("sum", "taught", 0.75)}>
        冷めていくコーヒー
      </Cap>
      <Cap y={485} size={80} color={COL.gold} opacity={on("same", "taught")}>
        <Tex src="e" />
      </Cap>
      <Cap y={140} size={44} color={COL.gold} opacity={on("prop2", "taught")}>
        今の量に比例して、少しずつ変わり続ける
      </Cap>
      <Cap y={380} size={46} color={COL.faint} opacity={on("taught", "unk")}>
        <Tex src="e = 2.718\ldots" />　小数の続く数
      </Cap>
      <Cap y={520} size={64} color={COL.gold} weight={700} opacity={on("def1", "unk")}>
        自分と同じ速さで変わる数
      </Cap>
      <Cap y={640} size={48} opacity={on("def2", "unk")}>
        増えることと減ることを測る、自然の物差し
      </Cap>
      <Cap y={460} size={52} opacity={on("unk", "epi")}>
        まだ分かっていないこと
      </Cap>
      <Cap y={400} size={90} opacity={on("epi", "digits")}>
        <span style={{ color: COL.gold }}>
          <Tex src="e" />
        </span>
        <Tex src="\ +\ \pi\ =\ ?" />
      </Cap>
      <Cap y={600} size={40} color={COL.faint} opacity={on("noproof", "digits")}>
        分数で表せないことを、まだ誰も証明していない
      </Cap>
      {/* 最後に流れていく数字 */}
      <div
        style={{
          position: "absolute",
          top: 470,
          left: 0,
          whiteSpace: "nowrap",
          fontFamily: "KaTeX_Main",
          fontSize: 88,
          letterSpacing: "0.12em",
          color: COL.fg,
          opacity: on("digits", n + 1) * (1 - ramp(t, end - 2.5, 2)),
          transform: `translateX(${lerp(1300, -1500, (t - at("digits")) / Math.max(1, end - at("digits")))}px)`,
        }}
      >
        <span style={{ color: COL.gold }}>2.718</span>
        {E_DIGITS.slice(5, 120)}
      </div>

      {/* ナレーション */}
      {voices.map((v, i) =>
        v ? (
          <Sequence key={i} from={Math.round(starts[i] * fps)}>
            <Audio src={staticFile(v)} />
          </Sequence>
        ) : null,
      )}
      {bgm ? (
        <Audio
          src={staticFile(`bgm/${bgm}`)}
          volume={(f) =>
            interpolate(f, [0, 60, durationInFrames - 120, durationInFrames], [0, BGM_VOLUME, BGM_VOLUME, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
          loop
        />
      ) : null}

      {/* 極小の字幕（既定はオフ） */}
      {subtitles
        ? lines.map((_, i) => (
            <Cap key={i} y={1010} size={26} color={COL.faint} opacity={on(i, i + 1)}>
              {L(i)}
            </Cap>
          ))
        : null}
    </AbsoluteFill>
  );
};
