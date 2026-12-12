import React from "react";
import { useCurrentFrame } from "remotion";
import { NarrationChunk } from "../types";
import { COLORS, FONTS } from "../theme";

interface SceneHeaderProps {
  chapter?: string;
  heading?: string;
}

export const SceneHeader: React.FC<SceneHeaderProps> = ({ chapter, heading }) => {
  if (!chapter && !heading) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: 46,
        left: 64,
        right: 64,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        pointerEvents: "none",
      }}
    >
      {chapter && (
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 4,
            backgroundColor: COLORS.neutralBg,
            border: `1.5px solid ${COLORS.frameStroke}`,
            borderRadius: 6,
            padding: "6px 16px",
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 20,
            color: COLORS.ink,
            letterSpacing: "0.03em",
          }}
        >
          {chapter}
        </div>
      )}
      {heading && (
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 42,
            color: COLORS.ink,
            letterSpacing: "0.02em",
            textAlign: "center",
            maxWidth: 1220,
            lineHeight: 1.25,
            wordBreak: "keep-all",
            overflowWrap: "anywhere",
          }}
        >
          {heading}
        </div>
      )}
    </div>
  );
};

interface SubtitleBoxProps {
  narration: NarrationChunk[];
}

export const SubtitleBox: React.FC<SubtitleBoxProps> = ({ narration }) => {
  const frame = useCurrentFrame();
  const active = narration.find(
    (c) => frame >= c.startFrame && frame < c.startFrame + c.durationFrames
  );
  if (!active) return null;
  let shown = active.text;
  if (shown.length > 28 && !shown.includes("\n")) {
    const mid = shown.length / 2;
    let best = -1;
    for (let i = 6; i < shown.length - 6; i++) {
      if ("、。！？".includes(shown[i]) && (best < 0 || Math.abs(i - mid) < Math.abs(best - mid))) best = i;
    }
    if (best > 0 && Math.abs(best - mid) < shown.length * 0.3) shown = shown.slice(0, best + 1) + "\n" + shown.slice(best + 1);
  }

  return (
    <div
      style={{
        position: "absolute",
        bottom: 48,
        left: 96,
        right: 96,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          backgroundColor: COLORS.white,
          border: `1.5px solid ${COLORS.ink}`,
          borderRadius: 6,
          padding: "14px 32px",
          maxWidth: 1540,
          boxShadow: "0 3px 0 rgba(42, 39, 36, 0.08)",
        }}
      >
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 30,
            color: COLORS.ink,
            lineHeight: 1.4,
            textAlign: "center",
            whiteSpace: "pre-line",
            wordBreak: "keep-all",
            overflowWrap: "anywhere",
          }}
        >
          {shown}
        </div>
      </div>
    </div>
  );
};
