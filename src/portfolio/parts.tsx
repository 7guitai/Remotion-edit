import React from "react";
import {
  Audio,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { fontFamily } from "../theme";

export const PALETTE = {
  bg: "#fff8ee",
  navy: "#1f3a5f",
  gold: "#f2b134",
  goldDark: "#c98a12",
  yellow: "#ffe14d",
  red: "#e5484d",
  green: "#2ea56f",
  text: "#2b2b2b",
  sub: "#7a7a7a",
  card: "#ffffff",
};

// start フレームでポンと出る（0→1、少し行き過ぎる）
export const usePop = (start: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({
    frame: frame - start,
    fps,
    config: { damping: 11, stiffness: 160, mass: 0.7 },
  });
};

// 出現と同時に効果音
export const Pop: React.FC<{
  at: number;
  sound?: "pop" | "ding";
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ at, sound = "pop", style, children }) => {
  const s = usePop(at);
  return (
    <div
      style={{
        transform: `scale(${s})`,
        opacity: Math.min(1, s * 1.5),
        ...style,
      }}
    >
      {children}
      <Sequence from={at} durationInFrames={30} layout="none">
        <Audio src={staticFile(`se/${sound}.wav`)} volume={sound === "pop" ? 0.5 : 0.35} />
      </Sequence>
    </div>
  );
};

export const Coin: React.FC<{ size?: number; label?: string }> = ({
  size = 120,
  label = "¥",
}) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <circle cx="50" cy="54" r="44" fill={PALETTE.goldDark} />
    <circle cx="50" cy="48" r="44" fill={PALETTE.gold} />
    <circle cx="50" cy="48" r="34" fill="none" stroke="#fff3c4" strokeWidth="4" />
    <text
      x="50"
      y="62"
      textAnchor="middle"
      fontFamily={fontFamily}
      fontWeight={800}
      fontSize="40"
      fill="#fff8e0"
    >
      {label}
    </text>
  </svg>
);

// 横から見たコインの山（count 枚）
export const CoinStack: React.FC<{ count: number; appearAt?: number; width?: number }> = ({
  count,
  appearAt = 0,
  width = 180,
}) => {
  const frame = useCurrentFrame();
  const h = width * 0.16;
  return (
    <div style={{ position: "relative", width, height: h * (count + 2.5) }}>
      {Array.from({ length: count }, (_, i) => {
        const t = interpolate(frame, [appearAt + i * 3, appearAt + i * 3 + 8], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 0,
              bottom: i * h + (1 - t) * 120,
              opacity: t,
              width,
              height: h * 2,
            }}
          >
            <svg width={width} height={h * 2} viewBox="0 0 100 32">
              <ellipse cx="50" cy="20" rx="48" ry="11" fill={PALETTE.goldDark} />
              <rect x="2" y="12" width="96" height="8" fill={PALETTE.goldDark} />
              <ellipse cx="50" cy="12" rx="48" ry="11" fill={PALETTE.gold} />
              <ellipse cx="50" cy="12" rx="34" ry="7" fill="none" stroke="#fff3c4" strokeWidth="2" />
            </svg>
          </div>
        );
      })}
    </div>
  );
};

export const Card: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ children, style }) => (
  <div
    style={{
      background: PALETTE.card,
      borderRadius: 32,
      boxShadow: "0 14px 40px rgba(31,58,95,0.14)",
      fontFamily,
      fontWeight: 800,
      color: PALETTE.text,
      ...style,
    }}
  >
    {children}
  </div>
);

export const Note: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div
    style={{
      position: "absolute",
      right: 60,
      top: 56,
      fontFamily,
      fontWeight: 500,
      fontSize: 26,
      color: PALETTE.sub,
    }}
  >
    {children}
  </div>
);

// 0 → to まで数え上げる
export const useCount = (from: number, start: number, end: number, to: number) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const eased = 1 - Math.pow(1 - t, 3);
  return from + (to - from) * eased;
};

export const Warning: React.FC<{ size?: number }> = ({ size = 220 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path d="M50 6 L96 88 L4 88 Z" fill={PALETTE.red} stroke={PALETTE.red} strokeWidth="6" strokeLinejoin="round" />
    <rect x="45" y="32" width="10" height="32" rx="5" fill="white" />
    <circle cx="50" cy="75" r="6" fill="white" />
  </svg>
);

export const Bank: React.FC<{ size?: number }> = ({ size = 300 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path d="M50 6 L94 30 L6 30 Z" fill={PALETTE.navy} />
    <rect x="10" y="30" width="80" height="6" fill={PALETTE.navy} />
    {[18, 36, 54, 72].map((x) => (
      <rect key={x} x={x} y="40" width="10" height="40" fill="#c9d6e8" />
    ))}
    <rect x="6" y="82" width="88" height="10" rx="2" fill={PALETTE.navy} />
    <circle cx="50" cy="20" r="5" fill={PALETTE.gold} />
  </svg>
);
