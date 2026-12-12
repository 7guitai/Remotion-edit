import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { TitleCoverData } from "../types";
import { COLORS, FONTS, TONES } from "../theme";

interface Props {
  data: TitleCoverData;
  beat2Frame: number;
}

export const TitleCover: React.FC<Props> = ({ data, beat2Frame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titlePop = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const lineWidth = interpolate(frame, [8, 28], [0, 560], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const subOpacity = interpolate(frame, [14, 28], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const badgeTones = [TONES.peach, TONES.sky, TONES.mint, TONES.neutral];

  return (
    <div
      style={{
        position: "absolute",
        top: 120,
        bottom: 160,
        left: 140,
        right: 140,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 28,
      }}
    >
      {/* Eyebrow */}
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 22,
          fontWeight: 500,
          letterSpacing: "0.18em",
          color: COLORS.peachStroke,
          backgroundColor: COLORS.peachBg,
          border: `1.5px solid ${COLORS.peachStroke}`,
          borderRadius: 6,
          padding: "8px 22px",
          opacity: interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        {data.eyebrow}
      </div>

      {/* Main Title */}
      <div
        style={{
          fontFamily: FONTS.black,
          fontWeight: 900,
          fontSize: 78,
          color: COLORS.ink,
          textAlign: "center",
          lineHeight: 1.24,
          maxWidth: 1520,
          wordBreak: "keep-all",
          overflowWrap: "anywhere",
          transform: `translateY(${interpolate(titlePop, [0, 1], [16, 0])}px)`,
          opacity: titlePop,
        }}
      >
        {data.title}
      </div>

      {/* Divider */}
      <div
        style={{
          width: lineWidth,
          height: 3,
          backgroundColor: COLORS.frameStroke,
          borderRadius: 2,
        }}
      />

      {/* Subtitle */}
      <div
        style={{
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 32,
          color: COLORS.muted,
          textAlign: "center",
          maxWidth: 1300,
          lineHeight: 1.45,
          wordBreak: "keep-all",
          overflowWrap: "anywhere",
          opacity: subOpacity,
        }}
      >
        {data.subtitle}
      </div>

      {/* Keyword Badges */}
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: 18,
          marginTop: 12,
        }}
      >
        {data.badges.map((badge, idx) => {
          const trigger = Math.min(22 + idx * 6, Math.max(18, beat2Frame - 10) + idx * 5);
          const p = spring({
            frame: Math.max(0, frame - trigger),
            fps,
            config: { damping: 16, stiffness: 140 },
          });
          const tone = badgeTones[idx % badgeTones.length];
          return (
            <div
              key={idx}
              style={{
                backgroundColor: tone.bg,
                border: `1.5px solid ${tone.stroke}`,
                color: tone.text,
                borderRadius: 8,
                padding: "10px 24px",
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 24,
                opacity: p,
                transform: `translateY(${interpolate(p, [0, 1], [12, 0])}px)`,
              }}
            >
              {badge}
            </div>
          );
        })}
      </div>
    </div>
  );
};
