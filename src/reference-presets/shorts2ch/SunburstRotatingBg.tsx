import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";

// 放射状サンバースト背景。秒あたりの回転角で指定するので fps に依存しない
export const SunburstRotatingBg: React.FC<{
  rayCount?: number;
  colorA?: string;
  colorB?: string;
  degPerSec?: number;
}> = ({ rayCount = 24, colorA = "#F7931E", colorB = "#FFD046", degPerSec = 6 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const slice = 360 / rayCount;
  const size = Math.ceil(Math.hypot(width, height)) + 4;
  return (
    <AbsoluteFill style={{ backgroundColor: colorB, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          width: size,
          height: size,
          left: (width - size) / 2,
          top: (height - size) / 2,
          background: `repeating-conic-gradient(from 0deg, ${colorA} 0deg ${slice}deg, ${colorB} ${slice}deg ${slice * 2}deg)`,
          transform: `rotate(${(frame / fps) * degPerSec}deg)`,
        }}
      />
    </AbsoluteFill>
  );
};
