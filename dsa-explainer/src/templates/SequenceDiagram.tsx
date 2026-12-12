import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SequenceDiagramData } from "../types";
import { COLORS, FONTS, TONES } from "../theme";
import { TechIcon } from "../components/TechIcons";

interface Props {
  data: SequenceDiagramData;
  beat2Frame: number;
}

export const SequenceDiagram: React.FC<Props> = ({ data, beat2Frame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftX = 370;
  const rightX = 1230;
  const topY = 126;
  const bottomY = 600; // Round 2 upgrade: bottomY 600 & 420px vertical budget
  const stepBudget = 420;
  const stepCount = Math.max(1, data.steps.length);
  const stepSpacing = stepBudget / (stepCount + 0.5);

  const leftTone = TONES[data.leftActor.tone ?? "sky"];
  const rightTone = TONES[data.rightActor.tone ?? "mint"];
  const phaseTone = TONES[data.phaseTone ?? "peach"];

  return (
    <div
      style={{
        position: "absolute",
        top: 150,
        left: 160,
        width: 1600,
        height: 660,
      }}
    >
      {/* Left & Right Actor Headers */}
      {[
        { actor: data.leftActor, x: leftX, tone: leftTone },
        { actor: data.rightActor, x: rightX, tone: rightTone },
      ].map(({ actor, x, tone }, idx) => {
        const p = spring({
          frame: Math.max(0, frame - idx * 5),
          fps,
          config: { damping: 16, stiffness: 140 },
        });
        return (
          <div
            key={idx}
            style={{
              position: "absolute",
              left: x - 145,
              top: 10,
              width: 290,
              height: 98,
              backgroundColor: COLORS.white,
              border: `2px solid ${tone.stroke}`,
              borderRadius: 12,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 14,
              padding: "0 18px",
              boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
              opacity: p,
            }}
          >
            <div
              style={{
                width: 56,
                height: 56,
                borderRadius: 8,
                backgroundColor: tone.bg,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
              }}
            >
              <TechIcon type={actor.icon} size={40} stroke={tone.stroke} fill={COLORS.white} />
            </div>
            <div style={{ display: "flex", flexDirection: "column" }}>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 23,
                  color: COLORS.ink,
                }}
              >
                {actor.label}
              </span>
              {actor.sublabel && (
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 15,
                    color: COLORS.muted,
                  }}
                >
                  {actor.sublabel}
                </span>
              )}
            </div>
          </div>
        );
      })}

      {/* SVG Lifelines, Phase Block, Steps, and Status Line */}
      <svg
        width={1600}
        height={660}
        viewBox="0 0 1600 660"
        style={{ position: "absolute", inset: 0, overflow: "visible" }}
      >
        {/* Tinted left phase block */}
        {data.phaseLabel && (
          <g>
            <rect
              x={84}
              y={142}
              width={186}
              height={420}
              rx={10}
              fill={phaseTone.bg}
              fillOpacity={0.55}
              stroke={phaseTone.stroke}
              strokeWidth={1.8}
            />
            <text
              x={177}
              y={352}
              textAnchor="middle"
              fill={phaseTone.text}
              fontFamily={FONTS.sans}
              fontWeight={700}
              fontSize={22}
            >
              {data.phaseLabel}
            </text>
          </g>
        )}

        {/* Vertical Lifelines */}
        <line
          x1={leftX}
          y1={topY}
          x2={leftX}
          y2={bottomY}
          stroke={COLORS.frameStroke}
          strokeWidth={2.5}
          strokeDasharray="10 8"
        />
        <line
          x1={rightX}
          y1={topY}
          x2={rightX}
          y2={bottomY}
          stroke={COLORS.frameStroke}
          strokeWidth={2.5}
          strokeDasharray="10 8"
        />

        {/* Sequence Steps */}
        {data.steps.map((step, idx) => {
          const y = 166 + idx * stepSpacing;
          const start = step.beat === 2 ? beat2Frame + (idx % 2) * 10 : 8 + idx * 14;
          const prog = interpolate(frame, [start, start + 18], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });

          const x1 = step.from === "left" ? leftX : rightX;
          const x2 = step.to === "left" ? leftX : rightX;
          const curX = x1 + (x2 - x1) * prog;
          const dir = Math.sign(x2 - x1);
          const tone = TONES[step.tone ?? "sky"];
          const stroke = step.tone ? tone.stroke : COLORS.ink;
          const midX = (x1 + x2) / 2;

          return (
            <g key={idx} opacity={prog > 0.02 ? 1 : 0}>
              <line
                x1={x1}
                y1={y}
                x2={curX}
                y2={y}
                stroke={stroke}
                strokeWidth={3.5}
                strokeDasharray={step.dashed ? "10 7" : undefined}
              />
              {prog > 0.85 && (
                <polygon
                  points={`${x2},${y} ${x2 - dir * 15},${y - 8} ${x2 - dir * 15},${y + 8}`}
                  fill={stroke}
                />
              )}
              {prog > 0.25 && (
                <g
                  opacity={interpolate(prog, [0.25, 0.7], [0, 1], {
                    extrapolateLeft: "clamp",
                    extrapolateRight: "clamp",
                  })}
                >
                  <rect
                    x={midX - 270}
                    y={y - 42}
                    width={540}
                    height={34}
                    rx={6}
                    fill={COLORS.paperBg}
                  />
                  <text
                    x={midX}
                    y={y - 18}
                    textAnchor="middle"
                    fill={COLORS.ink}
                    fontFamily={FONTS.sans}
                    fontWeight={700}
                    fontSize={23}
                  >
                    {step.label}
                  </text>
                  {step.sublabel && (
                    <text
                      x={midX}
                      y={y + 24}
                      textAnchor="middle"
                      fill={COLORS.muted}
                      fontFamily={FONTS.mono}
                      fontSize={17}
                    >
                      {step.sublabel}
                    </text>
                  )}
                </g>
              )}
            </g>
          );
        })}

        {/* Beat-2 Dashed Status Line */}
        {data.statusNote && (() => {
          const p = spring({
            frame: Math.max(0, frame - (beat2Frame + 12)),
            fps,
            config: { damping: 16, stiffness: 130 },
          });
          const tone = TONES[data.statusNote.tone ?? "mint"];
          return (
            <g opacity={p}>
              <line
                x1={leftX - 80}
                y1={bottomY + 12}
                x2={rightX + 80}
                y2={bottomY + 12}
                stroke={tone.stroke}
                strokeWidth={2}
                strokeDasharray="8 6"
              />
              <rect
                x={800 - 340}
                y={bottomY - 12}
                width={680}
                height={46}
                rx={8}
                fill={tone.bg}
                stroke={tone.stroke}
                strokeWidth={2}
              />
              <text
                x={800}
                y={bottomY + 19}
                textAnchor="middle"
                fill={tone.text}
                fontFamily={FONTS.sans}
                fontWeight={700}
                fontSize={23}
              >
                {data.statusNote.text}
              </text>
            </g>
          );
        })()}
      </svg>
    </div>
  );
};
