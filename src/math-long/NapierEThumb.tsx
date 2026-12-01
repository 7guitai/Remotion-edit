import React from "react";
import { AbsoluteFill } from "remotion";
import { serif, Tex } from "../math-shorts/kit";

// 【ネイピア数の正体】のサムネイル（1280×720）。色は本編と同じ
const COL = {
  bg: "#0F141C",
  fg: "#F0F4F8",
  gold: "#F59E0B",
  emerald: "#10B981",
  faint: "rgba(240,244,248,0.35)",
};

const text = (size: number, color: string, weight = 700): React.CSSProperties => ({
  position: "absolute",
  fontFamily: serif,
  fontWeight: weight,
  fontSize: size,
  color,
  letterSpacing: "0.04em",
  lineHeight: 1.2,
  whiteSpace: "nowrap",
});

export const NapierEThumb: React.FC = () => {
  // 背景：1年を12回に分けた利息の階段と、e の曲線
  const X = (x: number) => 40 + x * 560;
  const Y = (v: number) => 660 - ((v - 1) / 1.8) * 420;
  let v = 1;
  let stairs = `M ${X(0)} ${Y(1)}`;
  for (let i = 1; i <= 12; i++) {
    stairs += ` H ${X(i / 12)}`;
    v *= 1 + 1 / 12;
    stairs += ` V ${Y(v)}`;
  }
  const curve = Array.from({ length: 61 }, (_, i) => `${X(i / 60)},${Y(Math.exp(i / 60))}`).join(" ");
  return (
    <AbsoluteFill style={{ backgroundColor: COL.bg }}>
      <svg width={1280} height={720} style={{ position: "absolute" }}>
        <path d={stairs} fill="none" stroke={COL.faint} strokeWidth={3} opacity={0.6} />
        <polyline points={curve} fill="none" stroke={COL.gold} strokeWidth={6} opacity={0.35} />
        <line x1={600} x2={600} y1={150} y2={640} stroke={COL.faint} strokeWidth={2} />
      </svg>
      <div style={{ ...text(40, COL.gold), left: 48, top: 36 }}>【ネイピア数の正体】</div>
      <div style={{ ...text(300, COL.gold), left: 150, top: 110 }}>
        <Tex src="e" />
      </div>
      <div style={{ ...text(56, COL.fg, 600), left: 120, top: 520 }}>
        <Tex src="2.71828\ldots" />
      </div>
      <div style={{ ...text(46, COL.fg), left: 650, top: 150 }}>
        利息を細かく分けると
      </div>
      <div style={{ ...text(62, COL.gold), left: 650, top: 210 }}>
        2.718…倍で止まる
      </div>
      <div style={{ ...text(46, COL.fg), left: 650, top: 330 }}>
        プレゼント交換の確率
      </div>
      <div style={{ ...text(62, COL.emerald), left: 650, top: 390 }}>
        いつも約37%
      </div>
      <div style={{ ...text(84, COL.fg), left: 650, top: 520 }}>なぜ同じ数？</div>
    </AbsoluteFill>
  );
};
