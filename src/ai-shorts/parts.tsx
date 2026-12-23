import React from "react";
import { interpolate, spring } from "remotion";

export const C = { ink: "#14171F", paper: "#FFFFFF", yellow: "#FFD21F", grid: "#F2BE00", red: "#F4312B", blue: "#1E57F0", mint: "#12B886", pale: "#EDF2FF", gray: "#AEB6C4" };
export const HEAD = '"Dela Gothic One", sans-serif';
export const BODY = '"MPLUSRounded1cXB", sans-serif';
export const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** t 秒の時点で、at 秒から始まる 0→1（少し行き過ぎて戻る） */
export const pop = (t: number, at: number, damping = 11) =>
  t < at ? 0 : spring({ frame: (t - at) * FPS, fps: FPS, config: { damping, mass: 0.5, stiffness: 170 } });
export const lin = (t: number, a: number, b: number, from = 0, to = 1) => interpolate(t, [a, b], [from, to], clamp);
/** at 秒に叩きつけたときの揺れ */
export const shake = (t: number, at: number, amp = 16) => {
  const d = t - at;
  return d < 0 || d > 0.45 ? 0 : Math.sin(d * 75) * amp * (1 - d / 0.45);
};

export type Mood = "ok" | "miss" | "retry" | "sad";
const BODY_COLOR: Record<Mood, string> = { ok: "#4C8DFF", miss: C.red, retry: "#FFB300", sad: "#9AA6BA" };

/** AI のロボット（viewBox 100×110） */
export const Robot: React.FC<{ mood: Mood; size: number; blink?: boolean; simple?: boolean; badge?: string }> = ({ mood, size, blink, simple, badge }) => {
  const sw = simple ? 6 : 4;
  return (
    <svg width={size} height={size * 1.1} viewBox="0 0 100 110" style={{ overflow: "visible", display: "block" }}>
      <g stroke={C.ink} strokeWidth={sw} strokeLinejoin="round" strokeLinecap="round">
        <line x1={50} y1={16} x2={50} y2={6} />
        <circle cx={50} cy={5} r={5} fill={mood === "ok" ? C.yellow : BODY_COLOR[mood]} />
        <rect x={30} y={92} width={13} height={14} rx={4} fill={C.ink} />
        <rect x={57} y={92} width={13} height={14} rx={4} fill={C.ink} />
        <rect x={3} y={38} width={12} height={24} rx={6} fill={BODY_COLOR[mood]} />
        <rect x={85} y={38} width={12} height={24} rx={6} fill={BODY_COLOR[mood]} />
        <rect x={12} y={16} width={76} height={badge ? 58 : 76} rx={18} fill={BODY_COLOR[mood]} />
        {badge ? <rect x={22} y={72} width={56} height={24} rx={8} fill="#fff" /> : null}
        <rect x={21} y={27} width={58} height={36} rx={11} fill={C.ink} strokeWidth={0} />
      </g>
      {mood === "miss" ? (
        <g stroke="#fff" strokeWidth={6} strokeLinecap="round">
          <path d="M31 37l12 14M43 37l-12 14M57 37l12 14M69 37l-12 14" />
        </g>
      ) : mood === "sad" ? (
        <g stroke="#fff" strokeWidth={6} strokeLinecap="round" fill="none">
          <path d="M31 48l12-7M57 41l12 7M42 58q8-7 16 0" />
        </g>
      ) : (
        <g fill="#7CFFCB">
          <ellipse cx={37} cy={44} rx={6} ry={blink ? 1.4 : 8.5} />
          <ellipse cx={63} cy={44} rx={6} ry={blink ? 1.4 : 8.5} />
          {simple ? null : <path d="M43 55q7 5 14 0" stroke="#7CFFCB" strokeWidth={3} fill="none" strokeLinecap="round" />}
        </g>
      )}
      {badge ? <text x={50} y={91} textAnchor="middle" fontSize={19} fontFamily={HEAD} fill={C.red}>{badge}</text> : null}
    </svg>
  );
};

export const Pill: React.FC<{ children: React.ReactNode; bg?: string; color?: string; size?: number; style?: React.CSSProperties }> = ({ children, bg = C.blue, color = "#fff", size = 40, style }) => (
  <div style={{ display: "inline-block", background: bg, color, fontFamily: HEAD, fontSize: size, lineHeight: 1.2, padding: "8px 24px 10px", borderRadius: 14, border: `5px solid ${C.ink}`, whiteSpace: "nowrap", ...style }}>{children}</div>
);

/** 蛍光ペン付きの大きい文字 */
export const Mark: React.FC<{ children: React.ReactNode; w?: number; color?: string }> = ({ children, w = 1, color = C.yellow }) => (
  <span style={{ backgroundImage: `linear-gradient(${color},${color})`, backgroundRepeat: "no-repeat", backgroundSize: `${w * 100}% 36%`, backgroundPosition: "0 88%", padding: "0 10px" }}>{children}</span>
);
