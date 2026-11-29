import React from "react";
import {
  AbsoluteFill,
  interpolate,
  random,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { toEasing } from "./easing";
import type { MotionSpec } from "./types";

// パンで画面端が見えないよう、移動量に応じて少し拡大する（中心を通る経路にして必要倍率を 1+|d| に抑える）
export const PAN_LIMIT = 0.15;

const progress = (
  frame: number,
  fps: number,
  durationInFrames: number,
  durationMs?: number | null,
) => {
  const len = durationMs
    ? Math.min(durationInFrames, Math.max(1, Math.round((durationMs * fps) / 1000)))
    : durationInFrames;
  return { len: Math.max(1, len - 1) };
};

// zoom / pan / punch を子要素（背景・人物など）にかけるレイヤー。秒ベースの指定をその場で fps に換算する。
export const MotionLayer: React.FC<{
  motion: MotionSpec;
  durationInFrames: number;
  shake?: boolean;
  children: React.ReactNode;
}> = ({ motion, durationInFrames, shake, children }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  let scale = 1;
  let x = 0;
  let y = 0;
  if (motion.type === "zoom") {
    const { len } = progress(frame, fps, durationInFrames, motion.duration_ms);
    scale = interpolate(frame, [0, len], [motion.from, motion.to], {
      easing: toEasing(motion.easing),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  } else if (motion.type === "pan") {
    const { len } = progress(frame, fps, durationInFrames, motion.duration_ms);
    const dx = Math.max(-PAN_LIMIT, Math.min(PAN_LIMIT, motion.dx));
    const dy = Math.max(-PAN_LIMIT, Math.min(PAN_LIMIT, motion.dy));
    const p = interpolate(frame, [0, len], [-0.5, 0.5], {
      easing: toEasing(motion.easing),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    x = dx * width * p;
    y = dy * height * p;
    scale = 1 + Math.max(Math.abs(dx), Math.abs(dy)) + 0.01;
  }
  if (shake) {
    // 冒頭 0.35 秒だけ減衰する揺れ（決定的な乱数でレンダーごとに同じ結果）
    const t = frame / fps;
    const amp = interpolate(t, [0, 0.35], [24, 0], { extrapolateRight: "clamp" });
    x += (random(`sx${frame}`) - 0.5) * 2 * amp;
    y += (random(`sy${frame}`) - 0.5) * 2 * amp;
    scale = Math.max(scale, 1 + (2 * 24) / Math.min(width, height));
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{ transform: `translate(${x}px, ${y}px) scale(${scale})`, transformOrigin: "50% 50%" }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
