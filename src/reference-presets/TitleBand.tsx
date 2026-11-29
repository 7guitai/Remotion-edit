import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily } from "../theme";

// 画面上部のタイトル帯（左からスライドイン）
export const TitleBand: React.FC<{ text: string; color?: string; background?: string }> = ({
  text,
  color = "#ffffff",
  background = "#e2504c",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 16, stiffness: 160 } });
  return (
    <div
      style={{
        position: "absolute",
        top: "10%",
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        transform: `translateX(${interpolate(s, [0, 1], [-1100, 0])}px)`,
      }}
    >
      <div
        style={{
          background,
          color,
          fontFamily,
          fontWeight: 800,
          fontSize: 64,
          padding: "18px 48px",
          borderRadius: 18,
          boxShadow: "0 8px 0 rgba(0,0,0,0.2)",
        }}
      >
        {text}
      </div>
    </div>
  );
};
