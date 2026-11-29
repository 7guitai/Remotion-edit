import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily } from "../theme";

// 感情マーク（！ ？ ♪ など）。ポンと出て小さく揺れる
export const EmotionMark: React.FC<{
  mark: string;
  x: number; // 画面幅に対する比率
  y: number; // 画面高さに対する比率
  delayFrames?: number;
  color?: string;
}> = ({ mark, x, y, delayFrames = 6, color = "#e2504c" }) => {
  const frame = useCurrentFrame() - delayFrames;
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 9, stiffness: 220 } });
  const wobble = Math.sin((frame / fps) * Math.PI * 4) * 6;
  if (frame < 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: `${x * 100}%`,
        top: `${y * 100}%`,
        transform: `translate(-50%, -50%) scale(${interpolate(s, [0, 1], [0, 1])}) rotate(${wobble}deg)`,
        fontFamily,
        fontWeight: 800,
        fontSize: 150,
        color,
        WebkitTextStroke: "10px #ffffff",
        paintOrder: "stroke fill",
      }}
    >
      {mark}
    </div>
  );
};
