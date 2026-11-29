import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { EnterType } from "./types";

// 要素の登場（pop / slide-up / fade）と、カット末尾の任意のフェードアウト
export const EnterExit: React.FC<{
  enter: EnterType;
  durationInFrames: number;
  delayFrames?: number;
  exitFrames?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ enter, durationInFrames, delayFrames = 0, exitFrames = 0, style, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = frame - delayFrames;
  const s = spring({ frame: f, fps, config: { damping: 14, stiffness: 180, mass: 0.6 } });
  let opacity = f < 0 ? 0 : 1;
  let transform = "";
  if (enter === "pop") {
    transform = `scale(${interpolate(s, [0, 1], [0.6, 1])})`;
    opacity = Math.min(opacity, interpolate(f, [0, 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  } else if (enter === "slide-up") {
    transform = `translateY(${interpolate(s, [0, 1], [60, 0])}px)`;
    opacity = Math.min(opacity, interpolate(f, [0, 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  } else if (enter === "fade") {
    opacity = interpolate(f, [0, Math.round(fps * 0.3)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  }
  if (exitFrames > 0) {
    opacity *= interpolate(frame, [durationInFrames - exitFrames, durationInFrames - 1], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }
  // 子要素は画面全体を基準に絶対配置できるよう、全画面のレイヤーとして描く
  return <AbsoluteFill style={{ ...style, opacity, transform }}>{children}</AbsoluteFill>;
};
