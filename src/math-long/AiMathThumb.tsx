import React from "react";
import { AbsoluteFill } from "remotion";
import { serif } from "../math-shorts/kit";

// 「AIが挑む数学の難問 完全解説」のサムネイル（1280×720）
const GOLD = "#F2C14E";
const CYAN = "#5AC8E8";
const s = (size: number, color: string): React.CSSProperties => ({
  position: "absolute",
  fontFamily: serif,
  fontWeight: 700,
  fontSize: size,
  color,
  lineHeight: 1.15,
  whiteSpace: "nowrap",
  textShadow: "0 4px 18px rgba(0,0,0,0.9)",
});

export const AiMathThumb: React.FC = () => {
  const zeros = [14.13, 21.02, 25.01, 30.42, 32.94, 37.59, 40.92, 43.33, 48.01, 49.77];
  const rows = Array.from({ length: 26 }, (_, i) => i);
  return (
    <AbsoluteFill style={{ backgroundColor: "#05070b" }}>
      <svg width={1280} height={720} style={{ position: "absolute" }}>
        {rows.map((i) => (
          <text key={i} x={760} y={20 + i * 28} fontFamily="monospace" fontSize={20} fill="#1f3a48">
            {"theorem riemann_hypothesis : ∀ s, ζ s = 0 → s.re = 1/2 := by".slice(0, 30 + ((i * 7) % 30))}
          </text>
        ))}
        <line x1={1080} y1={40} x2={1080} y2={690} stroke={CYAN} strokeWidth={4} strokeDasharray="12 10" opacity={0.8} />
        {zeros.map((z) => (
          <circle key={z} cx={1080} cy={700 - z * 13} r={11} fill={GOLD} />
        ))}
      </svg>
      <div style={{ ...s(44, "#ffffff"), left: 56, top: 44, background: "#c0392b", padding: "4px 18px" }}>完全解説</div>
      <div style={{ ...s(92, "#ffffff"), left: 56, top: 130 }}>AIが解いた？</div>
      <div style={{ ...s(150, GOLD), left: 50, top: 235 }}>リーマン予想</div>
      <div style={{ ...s(64, "#ffffff"), left: 60, top: 450 }}>
        証明は<span style={{ color: CYAN }}>1700万行</span>
      </div>
      <div style={{ ...s(64, "#ffffff"), left: 60, top: 545 }}>誰も読めない</div>
    </AbsoluteFill>
  );
};
