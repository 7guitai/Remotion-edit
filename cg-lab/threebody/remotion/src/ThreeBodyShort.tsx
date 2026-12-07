import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import timeline from "../../data/timeline.json";
import screen from "../../data/screen.json";

const FONT = "'Noto Sans JP', sans-serif";
const W = 1080, H = 1920;
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.7), 0 2px 6px rgba(0,0,0,0.55), 0 4px 22px rgba(0,0,0,0.45)";
const COL = ["#ff8a5c", "#ffd36b", "#7fb3ff"]; // 重さ 3・4・5（橙・黄・青白）
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.25) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));
const pop = (t: number, a: number) => interpolate(t, [a, a + 0.18, a + 0.3], [0.6, 1.08, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

type Scr = { sc: string; p: ([number, number] | null)[] };
const SCREEN = screen as Scr[];
const starXY = (frame: number, i: number): [number, number] | null => {
  const s = SCREEN[Math.min(frame, SCREEN.length - 1)];
  const p = s.p[i];
  return p ? [p[0] * W, p[1] * H] : null;
};

// ---------------------------------------------------------------- テロップ
const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: 230, left: 40, right: 40, textAlign: "center", fontFamily: FONT,
      fontWeight: 700, fontSize: 60, lineHeight: 1.38, letterSpacing: "0.02em", color: "#fff", whiteSpace: "pre-line",
      opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

// ---------------------------------------------------------------- 星の名札（線で星を指す）
const Tag: React.FC<{ xy: [number, number] | null; text: string; col: string; o: number; dx: number; dy: number; scale?: number; size?: number }> =
  ({ xy, text, col, o, dx, dy, scale = 1, size = 40 }) => {
    if (!xy || o <= 0) return null;
    const [x, y] = xy;
    const lx = x + dx, ly = y + dy;
    const r = 34;
    const len = Math.hypot(dx, dy);
    const sx = x + (dx / len) * r, sy = y + (dy / len) * r;
    return (
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }}>
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          <circle cx={x} cy={y} r={r} fill="none" stroke={col} strokeWidth={3} strokeOpacity={0.8} />
          <line x1={sx} y1={sy} x2={lx} y2={ly} stroke={col} strokeWidth={3} strokeOpacity={0.85} />
        </svg>
        <div style={{ position: "absolute", left: lx, top: ly, transform: `translate(${dx < 0 ? "-100%" : "0"}, -50%) scale(${scale})`,
          transformOrigin: dx < 0 ? "right center" : "left center", whiteSpace: "nowrap",
          padding: "6px 20px 8px", borderRadius: 30, background: "rgba(8,10,18,0.72)", border: `2px solid ${col}`,
          color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: size, textShadow: SHADOW }}>
          {text}
        </div>
      </div>
    );
  };

// 放す前: 3・4・5 の直角三角形（点線）と、星の重さ
const Setup: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const from = 10.0, to = 18.6;
  if (t < from || t > to) return null;
  const pts = [0, 1, 2].map((i) => starXY(frame, i));
  if (pts.some((p) => !p)) return null;
  const P = pts as [number, number][];
  const triO = fade(t, 11.6, edit.pyth.release + 0.4, 0.4);
  // 辺の長さ: 0-1 が 5、0-2 が 4、1-2 が 3（星 i の向かいの辺の長さ = 星 i の重さ）
  const sides: [number, number, string][] = [[0, 1, "5"], [0, 2, "4"], [1, 2, "3"]];
  const cx = (P[0][0] + P[1][0] + P[2][0]) / 3, cy = (P[0][1] + P[1][1] + P[2][1]) / 3;
  const draw = interpolate(t, [11.6, 13.0], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const tagO = fade(t, from + 0.3, to, 0.35);
  const offs: [number, number][] = [[90, -70], [40, 120], [-40, 120]];
  return (
    <>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: triO }}>
        {sides.map(([a, b, n], k) => {
          const L = Math.hypot(P[b][0] - P[a][0], P[b][1] - P[a][1]);
          const mx = (P[a][0] + P[b][0]) / 2, my = (P[a][1] + P[b][1]) / 2;
          const ox = mx - cx, oy = my - cy, ol = Math.hypot(ox, oy) || 1;
          return (
            <g key={k}>
              <line x1={P[a][0]} y1={P[a][1]} x2={P[b][0]} y2={P[b][1]} stroke="rgba(255,255,255,0.7)" strokeWidth={3}
                style={{ strokeDasharray: `${L * draw} ${L}` }} />
              <text x={mx + (ox / ol) * 40} y={my + (oy / ol) * 40 + 14} textAnchor="middle" fill="rgba(255,255,255,0.9)"
                fontFamily={FONT} fontWeight={700} fontSize={38} opacity={draw} style={{ textShadow: SHADOW }}>{n}</text>
            </g>
          );
        })}
      </svg>
      {[0, 1, 2].map((i) => (
        <Tag key={i} xy={P[i]} text={`重さ ${i + 3}`} col={COL[i]} o={tagO * fade(t, from + 0.3 + i * 0.25, to, 0.3)}
          dx={offs[i][0]} dy={offs[i][1]} scale={pop(t, from + 0.3 + i * 0.25)} />
      ))}
    </>
  );
};

// はじき飛ばされた星と、残ったペア
const Eject: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const a = 35.5, b = 41.6;
  if (t < a || t > b) return null;
  const s0 = starXY(frame, 0);
  const p1 = starXY(frame, 1), p2 = starXY(frame, 2);
  const mid: [number, number] | null = p1 && p2 ? [(p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2] : null;
  const inFrame = (p: [number, number] | null) => p && p[0] > 60 && p[0] < W - 60 && p[1] > 120 && p[1] < H - 120;
  return (
    <>
      {inFrame(s0) && <Tag xy={s0} text="重さ3（いちばん軽い）" col={COL[0]} o={fade(t, a, b, 0.3)} dx={-70} dy={60} scale={pop(t, a)} size={36} />}
      {inFrame(mid) && <Tag xy={mid} text="重さ4と5のペア" col={COL[2]} o={fade(t, 38.3, b, 0.3)} dx={80} dy={-70} scale={pop(t, 38.3)} size={36} />}
    </>
  );
};

// 経過時間（星の時間で何年たったか）
const Clock: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const segs = [
    { a: edit.pyth.release - 0.6, b: edit.pyth.to },
    { a: edit.eight.from + 0.3, b: edit.duration - 0.6 },
  ];
  const s = segs.find((x) => t >= x.a && t < x.b);
  if (!s) return null;
  const o = fade(t, s.a, s.b, 0.35);
  const y = (timeline.years as number[])[Math.min(frame, timeline.years.length - 1)];
  return (
    <div style={{ position: "absolute", right: 44, top: 70, textAlign: "right", opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ display: "inline-block", padding: "8px 26px 10px", borderRadius: 26, background: "rgba(8,10,18,0.55)",
        border: "2px solid rgba(255,255,255,0.18)" }}>
        <div style={{ fontSize: 26, fontWeight: 700, opacity: 0.85 }}>経過時間</div>
        <div style={{ fontSize: 62, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.05 }}>
          {y.toFixed(1)}<span style={{ fontSize: 34, marginLeft: 6 }}>年</span>
        </div>
      </div>
    </div>
  );
};

// 小さな注記・見出し
const Chip: React.FC<{ t: number; a: number; b: number; children: React.ReactNode; top?: number; bottom?: number; size?: number }> =
  ({ t, a, b, children, top, bottom, size = 34 }) => {
    if (t < a || t > b) return null;
    return (
      <div style={{ position: "absolute", left: 0, right: 0, top, bottom, textAlign: "center", opacity: fade(t, a, b, 0.3) }}>
        <div style={{ display: "inline-block", padding: "8px 26px 10px", borderRadius: 30, background: "rgba(8,10,18,0.6)",
          border: "2px solid rgba(255,255,255,0.2)", color: "#fff", fontFamily: FONT, fontWeight: 700, fontSize: size,
          textShadow: SHADOW, transform: `scale(${pop(t, a)})` }}>{children}</div>
      </div>
    );
  };

export const ThreeBodyShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  // 場面の切り替わり（2体 → 3体、3体 → 8の字）は黒をはさむ
  const dip = (c: number) => interpolate(Math.abs(t - c), [0, 0.28], [1, 0], clamp);
  const black = Math.max(interpolate(t, [0, 0.5], [1, 0], clamp), interpolate(t, [edit.duration - 0.7, edit.duration], [0, 1], clamp),
    dip(edit.two.to), dip(edit.eight.from));
  const years = (timeline.years as number[])[Math.min(frame, timeline.years.length - 1)];
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 24%, rgba(0,0,0,0) 76%, rgba(0,0,0,0.35) 100%)" }} />
      <Setup t={t} frame={frame} />
      <Eject t={t} frame={frame} />
      <Clock t={t} frame={frame} />
      <Chip t={t} a={16.2} b={26.4} bottom={150} size={28}>※ 速く動くところは、時間をゆっくり進めています</Chip>
      <Chip t={t} a={43.2} b={48.0} bottom={170}>{`${Math.round(years)}年分の、3つの星の道すじ`}</Chip>
      <Chip t={t} a={49.2} b={53.2} bottom={170}>3つとも同じ重さ</Chip>
      <Chip t={t} a={56.3} b={60.6} bottom={170}>「8の字解」 1993年に発見</Chip>
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: black }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
