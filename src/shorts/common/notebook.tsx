import { loadFont } from "@remotion/fonts";
import React from "react";
import { interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT } from "./theme";

// =====================================================================
// 「AIノート」演出キット
// 競合の AI チャンネル（暗い背景＋金・赤のギラギラ文字）と差別化するための、
// 白い紙のノートに「書き込んでいく」演出。手書き風フォント・付箋・蛍光ペン・
// 手描きの丸・矢印・ハンコ（判定）など。どれもフレームに合わせて“描かれていく”。
// =====================================================================

export const HAND = "KleeOne";
loadFont({ family: HAND, url: staticFile("fonts/KleeOne-600.ttf"), weight: "600" });
loadFont({ family: HAND, url: staticFile("fonts/KleeOne-400.ttf"), weight: "400" });

export const NOTE = {
  paper: "#fffdf7",
  rule: "rgba(46,156,98,0.13)",
  margin: "rgba(229,72,77,0.22)",
  ink: "#1c2621",
  pencil: "#3b4a43",
  green: "#2e9c62",
  mint: "#8fd6a8",
  pale: "#e7f6ec",
  marker: "#fff1a8",
  red: "#e5484d",
  blue: "#3a7bd5",
  sticky: ["#fff3a6", "#d9f5e3", "#ffe0e8", "#dcecff"],
};

const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };

// 罫線ノートの背景（左に赤いマージン線、右上にリング穴）
export const NotebookPaper: React.FC<{ width: number; height: number; ruleGap?: number; marginX?: number; holes?: boolean }> = ({
  width,
  height,
  ruleGap = 64,
  marginX = 110,
  holes = true,
}) => (
  <div style={{ position: "absolute", left: 0, top: 0, width, height, background: NOTE.paper, overflow: "hidden" }}>
    <div
      style={{
        position: "absolute",
        inset: 0,
        backgroundImage: `linear-gradient(${NOTE.rule} 2px, transparent 2px)`,
        backgroundSize: `100% ${ruleGap}px`,
        backgroundPosition: `0 ${ruleGap - 8}px`,
      }}
    />
    <div style={{ position: "absolute", left: marginX, top: 0, width: 3, height, background: NOTE.margin }} />
    {holes
      ? new Array(Math.floor(height / 220)).fill(0).map((_, i) => (
          <div key={i} style={{ position: "absolute", left: 34, top: 120 + i * 220, width: 30, height: 30, borderRadius: 15, background: "#e9e4d8", boxShadow: "inset 0 2px 4px rgba(0,0,0,0.15)" }} />
        ))
      : null}
    {/* 紙のムラ（ごく薄いノイズ代わりのグラデーション） */}
    <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 30% 20%, rgba(255,255,255,0.6), transparent 60%), radial-gradient(ellipse at 80% 90%, rgba(232,224,200,0.25), transparent 60%)" }} />
  </div>
);

// 手書きで1文字ずつ書かれていく文字
export const HandText: React.FC<{
  children: string;
  at: number;
  size: number;
  color?: string;
  cps?: number; // 1秒あたりの文字数
  style?: React.CSSProperties;
  weight?: 400 | 600;
}> = ({ children, at, size, color = NOTE.ink, cps = 18, style, weight = 600 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = Math.max(0, Math.floor(((frame - at) / fps) * cps));
  const shown = children.slice(0, n);
  return (
    <span style={{ fontFamily: HAND, fontWeight: weight, fontSize: size, color, lineHeight: 1.35, whiteSpace: "pre-wrap", ...style }}>
      {shown}
      <span style={{ opacity: 0 }}>{children.slice(n)}</span>
    </span>
  );
};

// 蛍光ペン：左から右へ引かれる
export const Marker: React.FC<{ children: React.ReactNode; at: number; color?: string; dur?: number }> = ({ children, at, color = NOTE.marker, dur = 10 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + dur], [0, 1], clamp);
  return (
    <span
      style={{
        backgroundImage: `linear-gradient(transparent 55%, ${color} 55%, ${color} 92%, transparent 92%)`,
        backgroundSize: `${p * 100}% 100%`,
        backgroundRepeat: "no-repeat",
        padding: "0 4px",
      }}
    >
      {children}
    </span>
  );
};

// 手描きの丸（少しゆがんだ楕円が描かれていく）
export const HandCircle: React.FC<{ x: number; y: number; w: number; h: number; at: number; color?: string; stroke?: number; dur?: number }> = ({
  x,
  y,
  w,
  h,
  at,
  color = NOTE.red,
  stroke = 6,
  dur = 14,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + dur], [0, 1], clamp);
  // 1周と少し（描き始めと終わりが重なる手描きらしさ）
  const rx = w / 2;
  const ry = h / 2;
  const d = `M ${rx * 1.9} ${ry * 0.55} C ${rx * 2.15} ${ry * 1.4}, ${rx * 1.4} ${ry * 2.05}, ${rx} ${ry * 2} C ${rx * 0.3} ${ry * 1.95}, ${-rx * 0.05} ${ry * 1.3}, ${rx * 0.05} ${ry * 0.8} C ${rx * 0.2} ${ry * 0.1}, ${rx * 1.2} ${-ry * 0.08}, ${rx * 1.7} ${ry * 0.25} C ${rx * 1.85} ${ry * 0.38}, ${rx * 1.95} ${ry * 0.5}, ${rx * 2.02} ${ry * 0.7}`;
  const len = (w + h) * 1.9;
  return (
    <svg style={{ position: "absolute", left: x, top: y, overflow: "visible" }} width={w} height={h}>
      <path d={d} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
    </svg>
  );
};

// 手描きの矢印（ゆるいカーブ＋矢じり）
export const HandArrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; at: number; color?: string; stroke?: number; bend?: number; dur?: number }> = ({
  x1,
  y1,
  x2,
  y2,
  at,
  color = NOTE.red,
  stroke = 6,
  bend = 0.25,
  dur = 12,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + dur], [0, 1], clamp);
  const head = interpolate(frame, [at + dur * 0.8, at + dur + 3], [0, 1], clamp);
  const mx = (x1 + x2) / 2 - (y2 - y1) * bend;
  const my = (y1 + y2) / 2 + (x2 - x1) * bend;
  const len = Math.hypot(x2 - x1, y2 - y1) * 1.3;
  const ang = Math.atan2(y2 - my, x2 - mx);
  const hl = 26;
  const a1 = ang + Math.PI * 0.82;
  const a2 = ang - Math.PI * 0.82;
  return (
    <svg style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }} width={1} height={1}>
      <path d={`M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
      <path
        d={`M ${x2 + Math.cos(a1) * hl} ${y2 + Math.sin(a1) * hl} L ${x2} ${y2} L ${x2 + Math.cos(a2) * hl} ${y2 + Math.sin(a2) * hl}`}
        fill="none"
        stroke={color}
        strokeWidth={stroke}
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity={head}
      />
    </svg>
  );
};

// 付箋：上から貼られる（少し傾いてペタッ）
export const Sticky: React.FC<{
  at: number;
  children: React.ReactNode;
  color?: string;
  width: number;
  rotate?: number;
  style?: React.CSSProperties;
}> = ({ at, children, color = NOTE.sticky[0], width, rotate = -3, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: frame - at, fps, config: { damping: 12, stiffness: 180 } });
  if (frame < at) return null;
  return (
    <div
      style={{
        width,
        background: color,
        padding: "28px 30px 30px",
        boxShadow: "0 10px 22px rgba(60,50,20,0.18), 0 2px 4px rgba(60,50,20,0.12)",
        transform: `translateY(${(1 - s) * -40}px) rotate(${rotate + (1 - s) * 6}deg) scale(${0.9 + s * 0.1})`,
        opacity: Math.min(1, s * 2),
        position: "relative",
        ...style,
      }}
    >
      {/* マスキングテープ */}
      <div style={{ position: "absolute", left: "50%", top: -16, width: 120, height: 34, marginLeft: -60, background: "rgba(180,220,200,0.75)", transform: "rotate(-4deg)" }} />
      {children}
    </div>
  );
};

// ハンコ（判定）：◎ ○ △ × や「採用」など
export const Stamp: React.FC<{ at: number; label: string; color?: string; size?: number; rotate?: number }> = ({ at, label, color = NOTE.red, size = 150, rotate = -12 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: frame - at, fps, config: { damping: 10, stiffness: 260, mass: 0.7 } });
  if (frame < at) return null;
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: size / 2,
        border: `${size * 0.06}px solid ${color}`,
        color,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: label.length > 2 ? size * 0.26 : label.length === 2 ? size * 0.34 : size * 0.5,
        whiteSpace: "nowrap",
        transform: `rotate(${rotate}deg) scale(${interpolate(s, [0, 1], [1.8, 1])})`,
        opacity: interpolate(frame - at, [0, 3], [0, 0.88], clamp),
        mixBlendMode: "multiply",
        letterSpacing: "0.04em",
        background: "rgba(255,255,255,0.0)",
      }}
    >
      {label}
    </div>
  );
};

// 手描きの下線（波線）
export const Squiggle: React.FC<{ x: number; y: number; w: number; at: number; color?: string }> = ({ x, y, w, at, color = NOTE.green }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + 12], [0, 1], clamp);
  const seg = 28;
  let d = `M 0 6`;
  for (let i = 0; i < w / seg; i++) d += ` q ${seg / 2} ${i % 2 ? 10 : -10} ${seg} 0`;
  return (
    <svg style={{ position: "absolute", left: x, top: y, overflow: "visible" }} width={w} height={14}>
      <path d={d} fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" strokeDasharray={w * 1.3} strokeDashoffset={w * 1.3 * (1 - p)} />
    </svg>
  );
};
