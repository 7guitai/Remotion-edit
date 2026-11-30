import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily } from "../../theme";
import { LAYOUT } from "./layout";
import { CardRole, ROLE_COLORS } from "./types";

// 白背景・太黒枠のテロップカード。左からの ease-out スライドイン（既定 220ms）
export const FramedCard: React.FC<{
  text: string;
  role: CardRole;
  enterFrom?: "left" | "none";
  enterDurationMs?: number;
  delayMs?: number;
  fontScale?: number;
  style?: React.CSSProperties;
}> = ({ text, role, enterFrom = "left", enterDurationMs = 220, delayMs = 0, fontScale = 1, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const start = Math.round((delayMs / 1000) * fps);
  if (frame < start) return null;
  const f = frame - start;
  const dur = Math.max(1, Math.round((enterDurationMs / 1000) * fps));
  const x =
    enterFrom === "left"
      ? interpolate(f, [0, dur], [-480, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) })
      : 0;
  const opacity = enterFrom === "left" ? interpolate(f, [0, dur], [0.2, 1], { extrapolateRight: "clamp" }) : 1;
  return (
    <div
      style={{
        background: "#FFFFFF",
        border: `${LAYOUT.cardBorderPx}px solid #000`,
        borderRadius: 6,
        padding: `${LAYOUT.cardPadY}px ${LAYOUT.cardPadX}px`,
        color: ROLE_COLORS[role],
        fontFamily,
        fontWeight: 800,
        fontSize: LAYOUT.fontSize * fontScale,
        lineHeight: LAYOUT.lineHeight,
        textAlign: "center",
        whiteSpace: "pre-line",
        boxShadow: "0 6px 0 rgba(0,0,0,0.18)",
        transform: `translateX(${x}px)`,
        opacity,
        ...style,
      }}
    >
      {text}
    </div>
  );
};
