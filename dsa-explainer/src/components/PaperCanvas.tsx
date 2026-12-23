import React from "react";
import { AbsoluteFill } from "remotion";
import { COLORS } from "../theme";

export const PaperCanvas: React.FC = () => {
  const inset = 22;
  const cornerSize = 12;
  const half = cornerSize / 2;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.paperBg,
        overflow: "hidden",
      }}
    >
      <svg
        width={1920}
        height={1080}
        viewBox="0 0 1920 1080"
        style={{ position: "absolute", inset: 0 }}
      >
        <defs>
          <pattern
            id="paper-grid-32"
            width={32}
            height={32}
            patternUnits="userSpaceOnUse"
          >
            <path
              d="M 32 0 L 0 0 0 32"
              fill="none"
              stroke={COLORS.gridLine}
              strokeWidth={1}
            />
          </pattern>
        </defs>

        {/* 32px graph-paper grid */}
        <rect width={1920} height={1080} fill="url(#paper-grid-32)" />

        {/* 22px inset 1.5px outer frame */}
        <rect
          x={inset}
          y={inset}
          width={1920 - inset * 2}
          height={1080 - inset * 2}
          fill="none"
          stroke={COLORS.frameStroke}
          strokeWidth={1.5}
        />

        {/* 4 corner 12x12px apricot squares */}
        {[
          [inset - half, inset - half],
          [1920 - inset - half, inset - half],
          [inset - half, 1080 - inset - half],
          [1920 - inset - half, 1080 - inset - half],
        ].map(([cx, cy], idx) => (
          <rect
            key={idx}
            x={cx}
            y={cy}
            width={cornerSize}
            height={cornerSize}
            fill={COLORS.cornerFill}
            stroke={COLORS.frameStroke}
            strokeWidth={1.5}
          />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
