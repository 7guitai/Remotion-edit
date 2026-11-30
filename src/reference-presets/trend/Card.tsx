import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { heavyFont } from "./font";
import { CARD } from "./layout";
import { TREND_COLORS, type CardRole } from "./types";

// 白地・太い黒枠・右下の硬い影のテロップカード。top は左からスライド、下段はポンと出る
export const Card: React.FC<{
  text: string;
  role: CardRole;
  fontSize: number;
  delayMs?: number;
  enter: "left" | "pop";
  style?: React.CSSProperties;
}> = ({ text, role, fontSize, delayMs = 0, enter, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const start = Math.round((delayMs / 1000) * fps);
  if (frame < start) return null;
  const f = frame - start;
  let transform = "";
  if (enter === "left") {
    const dur = Math.max(1, Math.round(0.22 * fps));
    const x = interpolate(f, [0, dur], [-480, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    transform = `translateX(${x}px)`;
  } else {
    const s = spring({ frame: f, fps, config: { damping: 12, stiffness: 280, mass: 0.6 } });
    transform = `scale(${interpolate(s, [0, 1], [0.55, 1])})`;
  }
  return (
    <div
      style={{
        background: "#fff",
        border: `${CARD.border}px solid #111`,
        boxShadow: `${CARD.shadow}px ${CARD.shadow}px 0 #111`,
        padding: `${CARD.padY}px ${CARD.padX}px`,
        color: TREND_COLORS[role],
        fontFamily: heavyFont,
        fontWeight: 900,
        fontSize,
        lineHeight: CARD.lineHeight,
        letterSpacing: "-0.01em",
        textAlign: "center",
        whiteSpace: "pre",
        transform,
        transformOrigin: "50% 50%",
        ...style,
      }}
    >
      {text}
    </div>
  );
};
