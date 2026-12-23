import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { NarrationChunk, SummaryTableData } from "../types";
import { atFrame } from "./ChunkTemplates";
import { COLORS, FONTS, TONES } from "../theme";

interface Props {
  data: SummaryTableData;
  beat2Frame: number;
  narration?: NarrationChunk[];
}

export const SummaryTable: React.FC<Props> = ({ data, beat2Frame, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pillPop = spring({
    frame: Math.max(0, frame - (data.pillAt !== undefined ? atFrame(narration ?? [], data.pillAt, 0) : beat2Frame + 4)),
    fps,
    config: { damping: 16, stiffness: 130 },
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 155,
        bottom: 165,
        left: 140,
        right: 140,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        gap: 28,
      }}
    >
      {/* Problem-to-Solution Table with 29px typography */}
      <div
        style={{
          backgroundColor: COLORS.white,
          border: `2px solid ${COLORS.frameStroke}`,
          borderRadius: 12,
          overflow: "hidden",
          boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
        }}
      >
        {/* Header Row */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1.15fr 1fr",
            backgroundColor: COLORS.neutralBg,
            borderBottom: `2px solid ${COLORS.frameStroke}`,
          }}
        >
          {data.columns.map((col, idx) => (
            <div
              key={idx}
              style={{
                padding: "18px 26px",
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 27,
                color: COLORS.ink,
                borderRight: idx < 2 ? `1.5px solid ${COLORS.gridLine}` : "none",
              }}
            >
              {col}
            </div>
          ))}
        </div>

        {/* Sequential Rows */}
        {data.rows.map((row, idx) => {
          const start = data.rowsAt && data.rowsAt[idx] !== undefined ? atFrame(narration ?? [], data.rowsAt[idx], idx) : idx < 2 ? 6 + idx * 12 : Math.min(beat2Frame - 8, 30 + (idx - 2) * 10);
          const p = spring({
            frame: Math.max(0, frame - start),
            fps,
            config: { damping: 16, stiffness: 130 },
          });
          const tone = TONES[row.tone ?? "mint"];
          return (
            <div
              key={idx}
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1.15fr 1fr",
                borderBottom: idx < data.rows.length - 1 ? `1.5px solid ${COLORS.gridLine}` : "none",
                opacity: p,
                transform: `translateY(${interpolate(p, [0, 1], [10, 0])}px)`,
              }}
            >
              <div
                style={{
                  padding: "22px 26px",
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 29,
                  color: COLORS.peachText,
                  borderRight: `1.5px solid ${COLORS.gridLine}`,
                  lineHeight: 1.35,
                  wordBreak: "keep-all",
                  overflowWrap: "anywhere",
                }}
              >
                {row.problem}
              </div>
              <div
                style={{
                  padding: "22px 26px",
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 29,
                  color: COLORS.ink,
                  borderRight: `1.5px solid ${COLORS.gridLine}`,
                  lineHeight: 1.35,
                  wordBreak: "keep-all",
                  overflowWrap: "anywhere",
                }}
              >
                {row.mechanism}
              </div>
              <div
                style={{
                  padding: "22px 26px",
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 29,
                  color: tone.text,
                  backgroundColor: tone.bg,
                  lineHeight: 1.35,
                  wordBreak: "keep-all",
                  overflowWrap: "anywhere",
                }}
              >
                {row.effect}
              </div>
            </div>
          );
        })}
      </div>

      {/* Beat-2 Synthesis Pill */}
      <div
        style={{
          alignSelf: "center",
          backgroundColor: COLORS.mintBg,
          border: `2px solid ${COLORS.mintStroke}`,
          borderRadius: 10,
          padding: "16px 38px",
          fontFamily: FONTS.sans,
          fontWeight: 700,
          fontSize: 29,
          color: COLORS.mintText,
          opacity: pillPop,
          transform: `translateY(${interpolate(pillPop, [0, 1], [12, 0])}px)`,
          textAlign: "center",
          wordBreak: "keep-all",
          overflowWrap: "anywhere",
        }}
      >
        {data.synthesisPill}
      </div>
    </div>
  );
};
