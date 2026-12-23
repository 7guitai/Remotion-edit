import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { TopologyFlowData } from "../types";
import { COLORS, FONTS, TONES } from "../theme";
import { TechIcon } from "../components/TechIcons";

interface Props {
  data: TopologyFlowData;
  beat2Frame: number;
}

export const TopologyFlow: React.FC<Props> = ({ data, beat2Frame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const nodeMap = new Map(data.nodes.map((n) => [n.id, n]));
  const NODE_W = 196;
  const NODE_H = 128;

  const getStartFrame = (beat: 1 | 2 | undefined, idx: number, baseOffset = 0) => {
    if (beat === 2) return beat2Frame + idx * 5;
    return baseOffset + idx * 6;
  };

  return (
    <div
      style={{
        position: "absolute",
        top: 150,
        left: 160,
        width: 1600,
        height: 650,
      }}
    >
      {/* SVG Layer: groups, masked edges, arrows, packets */}
      <svg
        width={1600}
        height={650}
        viewBox="0 0 1600 650"
        style={{ position: "absolute", inset: 0, overflow: "visible" }}
      >
        {/* Dashed group frames */}
        {(data.groups ?? []).map((g, idx) => {
          const start = getStartFrame(g.beat, idx, 2);
          const opacity = interpolate(frame, [start, start + 12], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          const tone = TONES[g.tone ?? "neutral"];
          return (
            <g key={`grp-${idx}`} opacity={opacity}>
              <rect
                x={g.x}
                y={g.y}
                width={g.w}
                height={g.h}
                rx={12}
                fill={tone.bg}
                fillOpacity={0.32}
                stroke={tone.stroke}
                strokeWidth={2}
                strokeDasharray="10 7"
              />
              <text
                x={g.x + 18}
                y={g.y + 30}
                fill={tone.text}
                fontFamily={FONTS.sans}
                fontWeight={700}
                fontSize={20}
              >
                {g.label}
              </text>
            </g>
          );
        })}

        {/* Edges with maskUnits="userSpaceOnUse" fix for strictly horizontal arrows */}
        {data.edges.map((edge, idx) => {
          const fromNode = nodeMap.get(edge.from);
          const toNode = nodeMap.get(edge.to);
          if (!fromNode || !toNode) return null;

          const start = getStartFrame(edge.beat, idx, 10);
          const progress = interpolate(frame, [start, start + 20], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });

          const dx = toNode.x - fromNode.x;
          const dy = toNode.y - fromNode.y;
          const dist = Math.hypot(dx, dy) || 1;
          const ux = dx / dist;
          const uy = dy / dist;

          // Edge endpoints just outside node box borders
          const padXFrom = Math.abs(ux) > 0.35 ? (NODE_W / 2 + 8) * Math.sign(ux) : ux * 60;
          const padYFrom = Math.abs(uy) > 0.35 ? (NODE_H / 2 + 8) * Math.sign(uy) : uy * 45;
          const padXTo = Math.abs(ux) > 0.35 ? (NODE_W / 2 + 12) * Math.sign(ux) : ux * 60;
          const padYTo = Math.abs(uy) > 0.35 ? (NODE_H / 2 + 12) * Math.sign(uy) : uy * 45;

          const x1 = fromNode.x + padXFrom;
          const y1 = fromNode.y + padYFrom;
          const x2 = toNode.x - padXTo;
          const y2 = toNode.y - padYTo;

          const midX = (x1 + x2) / 2;
          const midY = (y1 + y2) / 2 + (edge.curveY ?? 0);

          const pathD = edge.curveY
            ? `M ${x1} ${y1} Q ${midX} ${midY} ${x2} ${y2}`
            : `M ${x1} ${y1} L ${x2} ${y2}`;

          const pathLen = Math.hypot(x2 - x1, y2 - y1) * (edge.curveY ? 1.25 : 1.0) + 40;
          const tone = TONES[edge.tone ?? "neutral"];
          const strokeColor = edge.tone ? tone.stroke : COLORS.ink;
          const maskId = `edge-mask-${idx}`;

          // Arrowhead angle at destination
          const endDx = edge.curveY ? x2 - midX : x2 - x1;
          const endDy = edge.curveY ? y2 - midY : y2 - y1;
          const angle = Math.atan2(endDy, endDx);
          const arrowLen = 14;
          const ax1 = x2 - arrowLen * Math.cos(angle - Math.PI / 6);
          const ay1 = y2 - arrowLen * Math.sin(angle - Math.PI / 6);
          const ax2 = x2 - arrowLen * Math.cos(angle + Math.PI / 6);
          const ay2 = y2 - arrowLen * Math.sin(angle + Math.PI / 6);

          // Moving packet dot along path
          const packetCycle = ((frame - start) % 45) / 45;
          const showPacket = edge.packet !== false && progress >= 0.95;
          const t = packetCycle;
          const px = edge.curveY
            ? (1 - t) * (1 - t) * x1 + 2 * (1 - t) * t * midX + t * t * x2
            : x1 + (x2 - x1) * t;
          const py = edge.curveY
            ? (1 - t) * (1 - t) * y1 + 2 * (1 - t) * t * midY + t * t * y2
            : y1 + (y2 - y1) * t;

          const labelX = midX;
          const labelY = (edge.curveY ? (y1 + 2 * midY + y2) / 4 : midY) - 16;

          return (
            <g key={`edge-${idx}`}>
              <defs>
                <mask
                  id={maskId}
                  maskUnits="userSpaceOnUse"
                  x={0}
                  y={0}
                  width={1600}
                  height={650}
                >
                  <path
                    d={pathD}
                    fill="none"
                    stroke="#FFFFFF"
                    strokeWidth={18}
                    strokeDasharray={pathLen}
                    strokeDashoffset={pathLen * (1 - progress)}
                    strokeLinecap="round"
                  />
                </mask>
              </defs>

              <path
                d={pathD}
                fill="none"
                stroke={strokeColor}
                strokeWidth={3.5}
                strokeDasharray={edge.dashed ? "10 8" : undefined}
                strokeLinecap="round"
                mask={`url(#${maskId})`}
              />

              {progress > 0.85 && (
                <polygon
                  points={`${x2},${y2} ${ax1},${ay1} ${ax2},${ay2}`}
                  fill={strokeColor}
                  opacity={interpolate(progress, [0.85, 1], [0, 1], {
                    extrapolateLeft: "clamp",
                    extrapolateRight: "clamp",
                  })}
                />
              )}

              {showPacket && (
                <circle
                  cx={px}
                  cy={py}
                  r={6.5}
                  fill={tone.bg}
                  stroke={strokeColor}
                  strokeWidth={2.5}
                />
              )}

              {edge.label && progress > 0.45 && (
                <g
                  opacity={interpolate(progress, [0.45, 0.85], [0, 1], {
                    extrapolateLeft: "clamp",
                    extrapolateRight: "clamp",
                  })}
                >
                  <rect
                    x={labelX - Math.max(72, edge.label.length * 13 + 22) / 2}
                    y={labelY - 22}
                    width={Math.max(72, edge.label.length * 13 + 22)}
                    height={32}
                    rx={6}
                    fill={COLORS.paperBg}
                    stroke={strokeColor}
                    strokeWidth={1.2}
                  />
                  <text
                    x={labelX}
                    y={labelY - 1}
                    textAnchor="middle"
                    fill={strokeColor}
                    fontFamily={FONTS.sans}
                    fontWeight={700}
                    fontSize={19}
                  >
                    {edge.label}
                  </text>
                </g>
              )}
            </g>
          );
        })}
      </svg>

      {/* HTML Layer: Nodes */}
      {data.nodes.map((node, idx) => {
        const start = getStartFrame(node.beat, idx, 0);
        const p = spring({
          frame: Math.max(0, frame - start),
          fps,
          config: { damping: 16, stiffness: 140 },
        });
        const tone = TONES[node.tone ?? "neutral"];
        return (
          <div
            key={node.id}
            style={{
              position: "absolute",
              left: node.x - NODE_W / 2,
              top: node.y - NODE_H / 2,
              width: NODE_W,
              minHeight: NODE_H,
              backgroundColor: COLORS.white,
              border: `2px solid ${tone.stroke}`,
              borderRadius: 12,
              padding: "12px 14px",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              gap: 6,
              boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
              opacity: p,
              transform: `scale(${interpolate(p, [0, 1], [0.9, 1])})`,
            }}
          >
            <div
              style={{
                width: 64,
                height: 64,
                borderRadius: 10,
                backgroundColor: tone.bg,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <TechIcon type={node.icon} size={46} stroke={tone.stroke} fill={COLORS.white} />
            </div>
            <div
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 22,
                color: COLORS.ink,
                textAlign: "center",
                lineHeight: 1.25,
                wordBreak: "keep-all",
                overflowWrap: "anywhere",
              }}
            >
              {node.label}
            </div>
            {node.sublabel && (
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 16,
                  color: COLORS.muted,
                  textAlign: "center",
                }}
              >
                {node.sublabel}
              </div>
            )}
          </div>
        );
      })}

      {/* Thought Bubble */}
      {data.thoughtBubble && (() => {
        const tb = data.thoughtBubble;
        const start = tb.beat === 2 ? beat2Frame : 16;
        const p = spring({
          frame: Math.max(0, frame - start),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        return (
          <div
            style={{
              position: "absolute",
              left: tb.x,
              top: tb.y,
              transform: `translate(-50%, -50%) scale(${interpolate(p, [0, 1], [0.9, 1])})`,
              opacity: p,
              backgroundColor: COLORS.peachBg,
              border: `2px solid ${COLORS.peachStroke}`,
              borderRadius: 16,
              padding: "14px 24px",
              minWidth: 260,
              maxWidth: 520,
              boxShadow: "0 4px 0 rgba(184, 102, 40, 0.14)",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 23,
                color: COLORS.peachText,
                textAlign: "center",
                lineHeight: 1.38,
                wordBreak: "keep-all",
                overflowWrap: "anywhere",
              }}
            >
              {tb.text}
            </div>
          </div>
        );
      })()}

      {/* Bottom Callout Pill */}
      {data.callout && (() => {
        const c = data.callout;
        const start = c.beat === 2 ? beat2Frame + 4 : 24;
        const p = spring({
          frame: Math.max(0, frame - start),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        const tone = TONES[c.tone ?? "mint"];
        return (
          <div
            style={{
              position: "absolute",
              bottom: 6,
              left: "50%",
              transform: `translateX(-50%) translateY(${interpolate(p, [0, 1], [12, 0])}px)`,
              opacity: p,
              backgroundColor: tone.bg,
              border: `2px solid ${tone.stroke}`,
              borderRadius: 10,
              padding: "12px 30px",
              fontFamily: FONTS.sans,
              fontWeight: 700,
              fontSize: 24,
              color: tone.text,
              whiteSpace: "nowrap",
            }}
          >
            {c.text}
          </div>
        );
      })()}
    </div>
  );
};
