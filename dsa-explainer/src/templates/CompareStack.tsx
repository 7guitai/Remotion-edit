import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CompareStackData, NarrationChunk } from "../types";
import { atFrame } from "./ChunkTemplates";
import { COLORS, FONTS, TONES } from "../theme";

interface Props {
  data: CompareStackData;
  beat2Frame: number;
  narration?: NarrationChunk[];
}

export const CompareStack: React.FC<Props> = ({ data, beat2Frame, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardCount = data.cards.length;
  const gap = cardCount >= 3 ? 20 : 28;

  return (
    <div
      style={{
        position: "absolute",
        top: 155,
        bottom: 165,
        left: 160,
        right: 160,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        gap,
      }}
    >
      {data.cards.map((card, idx) => {
        const cat = (card as any).at;
        const start = cat !== undefined && narration ? atFrame(narration, cat, idx) : card.beat === 2 ? beat2Frame + (idx % 2) * 6 : idx * 10;
        const p = spring({
          frame: Math.max(0, frame - start),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        const tone = TONES[card.tone];
        return (
          <div
            key={idx}
            style={{
              position: "relative",
              backgroundColor: COLORS.white,
              border: `2px solid ${tone.stroke}`,
              borderRadius: 12,
              overflow: "hidden",
              boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
              opacity: p,
              transform: `translateY(${interpolate(p, [0, 1], [16, 0])}px)`,
            }}
          >
            {/* Pastel header strip */}
            <div
              style={{
                backgroundColor: tone.bg,
                borderBottom: `1.5px solid ${tone.stroke}`,
                padding: "18px 32px",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 16,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                {card.badge && (
                  <span
                    style={{
                      backgroundColor: COLORS.white,
                      border: `1.5px solid ${tone.stroke}`,
                      borderRadius: 6,
                      padding: "4px 14px",
                      fontFamily: FONTS.mono,
                      fontSize: 22,
                      fontWeight: 500,
                      color: tone.text,
                    }}
                  >
                    {card.badge}
                  </span>
                )}
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontWeight: 700,
                    fontSize: 40,
                    color: tone.text,
                  }}
                >
                  {card.title}
                </span>
                {card.subtitle && (
                  <span
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 27,
                      color: COLORS.muted,
                    }}
                  >
                    {card.subtitle}
                  </span>
                )}
              </div>

              {card.metric && (
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontWeight: 500,
                    fontSize: 31,
                    color: tone.text,
                    backgroundColor: COLORS.white,
                    border: `1.5px solid ${tone.stroke}`,
                    borderRadius: 8,
                    padding: "4px 16px",
                  }}
                >
                  {card.metric}
                </div>
              )}
            </div>

            {/* Points body */}
            <div
              style={{
                padding: cardCount >= 3 ? "20px 32px" : "28px 32px",
                display: "flex",
                flexWrap: "wrap",
                gap: "12px 36px",
              }}
            >
              {card.points.map((pt, pi) => (
                <div
                  key={pi}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 12,
                    fontFamily: FONTS.sans,
                    fontSize: 31,
                    color: COLORS.ink,
                    lineHeight: 1.4,
                    wordBreak: "keep-all",
                    overflowWrap: "anywhere",
                  }}
                >
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      backgroundColor: tone.stroke,
                      flexShrink: 0,
                    }}
                  />
                  <span>{pt}</span>
                </div>
              ))}
            </div>

            {card.cornerTag && (
              <div
                style={{
                  position: "absolute",
                  right: 18,
                  bottom: 12,
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  color: COLORS.muted,
                }}
              >
                {card.cornerTag}
              </div>
            )}
          </div>
        );
      })}

      {/* Beat-2 Bottom Takeaway Pill */}
      {data.takeaway && (() => {
        const p = spring({
          frame: Math.max(0, frame - ((data.takeaway as any).at !== undefined && narration ? atFrame(narration, (data.takeaway as any).at, 0) : beat2Frame + 6)),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        const tone = TONES[data.takeaway.tone ?? "mint"];
        return (
          <div
            style={{
              alignSelf: "center",
              backgroundColor: tone.bg,
              border: `2px solid ${tone.stroke}`,
              borderRadius: 10,
              padding: "12px 32px",
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 31,
              color: tone.text,
              opacity: p,
              transform: `translateY(${interpolate(p, [0, 1], [12, 0])}px)`,
              wordBreak: "keep-all",
              overflowWrap: "anywhere",
            }}
          >
            {data.takeaway.text}
          </div>
        );
      })()}
    </div>
  );
};
