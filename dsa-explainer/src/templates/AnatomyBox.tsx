import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AnatomyBoxData , NarrationChunk } from "../types";
import { atFrame } from "./ChunkTemplates";
import { COLORS, FONTS, TONES } from "../theme";

interface Props {
  data: AnatomyBoxData;
  beat2Frame: number;
  narration?: NarrationChunk[];
}

export const AnatomyBox: React.FC<Props> = ({ data, beat2Frame, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (data.mode === "segments") {
    const segments = data.segments ?? [];
    const totalWeight = segments.reduce((acc, s) => acc + (s.weight ?? 1), 0);
    return (
      <div
        style={{
          position: "absolute",
          top: 165,
          bottom: 165,
          left: 140,
          right: 140,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 32,
        }}
      >
        {data.rootLabel && (
          <div
            style={{
              backgroundColor: TONES[data.rootTone ?? "neutral"].bg,
              border: `2px solid ${TONES[data.rootTone ?? "neutral"].stroke}`,
              borderRadius: 10,
              padding: "12px 32px",
              minWidth: 320,
              maxWidth: 900,
              textAlign: "center",
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 32,
              color: TONES[data.rootTone ?? "neutral"].text,
              wordBreak: "keep-all",
              overflowWrap: "anywhere",
            }}
          >
            {data.rootLabel}
          </div>
        )}

        <div
          style={{
            width: "100%",
            display: "flex",
            border: `2.5px solid ${COLORS.frameStroke}`,
            borderRadius: 12,
            overflow: "hidden",
            boxShadow: "0 5px 0 rgba(42, 39, 36, 0.08)",
          }}
        >
          {segments.map((seg, idx) => {
            const start = seg.beat === 2 ? beat2Frame + idx * 5 : idx * 8;
            const p = spring({
              frame: Math.max(0, frame - start),
              fps,
              config: { damping: 16, stiffness: 130 },
            });
            const tone = TONES[seg.tone];
            const widthPct = ((seg.weight ?? 1) / totalWeight) * 100;
            return (
              <div
                key={idx}
                style={{
                  width: `${widthPct}%`,
                  backgroundColor: tone.bg,
                  borderRight: idx < segments.length - 1 ? `2px solid ${COLORS.frameStroke}` : "none",
                  padding: "36px 20px",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 10,
                  opacity: p,
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 700,
                    fontSize: 31,
                    color: tone.text,
                    textAlign: "center",
                    wordBreak: "keep-all",
                    overflowWrap: "anywhere",
                  }}
                >
                  {seg.label}
                </div>
                {seg.sublabel && (
                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 23,
                      color: COLORS.muted,
                      textAlign: "center",
                    }}
                  >
                    {seg.sublabel}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {data.caption && (
          <div
            style={{
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 29,
              color: COLORS.muted,
              textAlign: "center",
              wordBreak: "keep-all",
              overflowWrap: "anywhere",
            }}
          >
            {data.caption}
          </div>
        )}
      </div>
    );
  }

  // branchTree mode: auto-expanding centered root box + evenly spaced branches
  const branches = data.branches ?? [];
  const rootTone = TONES[data.rootTone ?? "peach"];
  const rootPop = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });

  const count = Math.max(1, branches.length);
  const svgW = 1560;
  const rootCenterX = svgW / 2;

  return (
    <div
      style={{
        position: "absolute",
        top: 155,
        bottom: 155,
        left: 180,
        right: 180,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      {/* Auto-expanding centered Root Box */}
      <div
        style={{
          backgroundColor: rootTone.bg,
          border: `2.5px solid ${rootTone.stroke}`,
          borderRadius: 12,
          padding: "18px 40px",
          minWidth: 340,
          maxWidth: 960,
          textAlign: "center",
          boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
          opacity: rootPop,
          transform: `translateY(${interpolate(rootPop, [0, 1], [12, 0])}px)`,
        }}
      >
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 36,
            color: rootTone.text,
            wordBreak: "keep-all",
            overflowWrap: "anywhere",
          }}
        >
          {data.rootLabel}
        </div>
        {data.rootSublabel && (
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 23,
              color: COLORS.muted,
              marginTop: 6,
            }}
          >
            {data.rootSublabel}
          </div>
        )}
      </div>

      {/* Connecting Branch SVG */}
      <svg width={svgW} height={96} viewBox={`0 0 ${svgW} 96`} style={{ overflow: "visible" }}>
        {branches.map((br, idx) => {
          const bx = ((idx + 0.5) / count) * svgW;
          const start = (br as { at?: number }).at !== undefined ? atFrame(narration ?? [], (br as { at?: number }).at, idx) : br.beat === 2 ? beat2Frame : 10 + idx * 5;
          const prog = interpolate(frame, [start, start + 16], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          const tone = TONES[br.tone];
          const pathD = `M ${rootCenterX} 0 L ${rootCenterX} 44 L ${bx} 44 L ${bx} 92`;
          const len = 44 + Math.abs(bx - rootCenterX) + 48;
          return (
            <path
              key={idx}
              d={pathD}
              fill="none"
              stroke={tone.stroke}
              strokeWidth={3}
              strokeDasharray={len}
              strokeDashoffset={len * (1 - prog)}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          );
        })}
      </svg>

      {/* Branch Cards Row */}
      <div
        style={{
          width: "100%",
          display: "flex",
          gap: 24,
          justifyContent: "center",
        }}
      >
        {branches.map((br, idx) => {
          const start = (br as { at?: number }).at !== undefined ? atFrame(narration ?? [], (br as { at?: number }).at, idx) + 6 : br.beat === 2 ? beat2Frame + 4 : 16 + idx * 6;
          const p = spring({
            frame: Math.max(0, frame - start),
            fps,
            config: { damping: 16, stiffness: 130 },
          });
          const tone = TONES[br.tone];
          return (
            <div
              key={idx}
              style={{
                flex: 1,
                backgroundColor: COLORS.white,
                border: `2px solid ${tone.stroke}`,
                borderRadius: 12,
                overflow: "hidden",
                boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
                opacity: p,
                transform: `translateY(${interpolate(p, [0, 1], [14, 0])}px)`,
              }}
            >
              <div
                style={{
                  backgroundColor: tone.bg,
                  borderBottom: `1.5px solid ${tone.stroke}`,
                  padding: "14px 20px",
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 29,
                  color: tone.text,
                  textAlign: "center",
                  wordBreak: "keep-all",
                  overflowWrap: "anywhere",
                }}
              >
                {br.label}
              </div>
              <div
                style={{
                  padding: "18px 20px",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 10,
                }}
              >
                {br.sublabel && (
                  <div
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 25,
                      color: COLORS.ink,
                      textAlign: "center",
                      lineHeight: 1.45,
                      wordBreak: "keep-all",
                      overflowWrap: "anywhere",
                    }}
                  >
                    {br.sublabel}
                  </div>
                )}
                {br.metric && (
                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 25,
                      fontWeight: 500,
                      color: tone.text,
                      backgroundColor: tone.bg,
                      border: `1.5px solid ${tone.stroke}`,
                      borderRadius: 6,
                      padding: "4px 14px",
                    }}
                  >
                    {br.metric}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Bottom Metric Pill / Caption */}
      {(data.metricPill || data.caption) && (() => {
        const p = spring({
          frame: Math.max(0, frame - (beat2Frame + 8)),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        return (
          <div
            style={{
              marginTop: 26,
              backgroundColor: COLORS.mintBg,
              border: `2px solid ${COLORS.mintStroke}`,
              borderRadius: 10,
              padding: "12px 30px",
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 28,
              color: COLORS.mintText,
              opacity: p,
              wordBreak: "keep-all",
              overflowWrap: "anywhere",
            }}
          >
            {data.metricPill ?? data.caption}
          </div>
        );
      })()}
    </div>
  );
};
