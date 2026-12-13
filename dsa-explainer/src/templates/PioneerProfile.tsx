import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { NarrationChunk, PioneerProfileData } from "../types";
import { atFrame } from "./ChunkTemplates";
import { COLORS, FONTS, TONES } from "../theme";

interface Props {
  data: PioneerProfileData;
  beat2Frame: number;
  narration?: NarrationChunk[];
}

const ArtifactPanel: React.FC<{ lines: string[]; at?: number[]; narration: NarrationChunk[]; frame: number; fps: number }> = ({ lines, at, narration, frame, fps }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
    {lines.map((l, i) => {
      const start = at && at[i] !== undefined ? atFrame(narration, at[i], i) : 10 + i * 14;
      const p = spring({ frame: Math.max(0, frame - start), fps, config: { damping: 15, stiffness: 140 } });
      const arrow = l === "↓";
      return (
        <div key={i} style={{ opacity: p, transform: `translateY(${interpolate(p, [0, 1], [10, 0])}px)`, fontFamily: arrow ? FONTS.sans : i === lines.length - 1 ? FONTS.black : FONTS.mono, fontWeight: i === lines.length - 1 ? 900 : 500, fontSize: arrow ? 34 : i === lines.length - 1 ? 64 : 40, color: arrow ? COLORS.muted : COLORS.ink, textAlign: "center", wordBreak: "keep-all" }}>
          {l}
        </div>
      );
    })}
  </div>
);


const IconArt: React.FC<{ kind: "gears" | "grid" | "plug"; frame: number; fps: number; cue: number }> = ({ kind, frame, fps, cue }) => {
  const cp = spring({ frame: Math.max(0, frame - cue), fps, config: { damping: 12, stiffness: 150 } });
  const p = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 15, stiffness: 120 } });
  const rot = frame * 0.8;
  const gear = (cx: number, cy: number, r: number, teeth: number, dir: number, fill: string, stroke: string) => (
    <g transform={`rotate(${rot * dir} ${cx} ${cy})`}>
      {Array.from({ length: teeth }).map((_, i) => (
        <rect key={i} x={cx - 7} y={cy - r - 12} width={14} height={18} rx={3} fill={fill} stroke={stroke} strokeWidth={2} transform={`rotate(${(360 / teeth) * i} ${cx} ${cy})`} />
      ))}
      <circle cx={cx} cy={cy} r={r} fill={fill} stroke={stroke} strokeWidth={2.5} />
      <circle cx={cx} cy={cy} r={r * 0.32} fill="#fff" stroke={stroke} strokeWidth={2} />
    </g>
  );
  return (
    <svg width={540} height={218} viewBox="0 0 420 170" style={{ opacity: p, transform: `scale(${interpolate(p, [0, 1], [0.9, 1])})` }}>
      {kind === "gears" && (
        <>
          {gear(120, 88, 46, 10, 1, COLORS.peachBg, COLORS.peachStroke)}
          {gear(205, 70, 30, 8, -1.5, COLORS.skyBg, COLORS.skyStroke)}
          <g>
            <rect x={268} y={28} width={120} height={120} rx={8} fill="#fff" stroke={COLORS.frameStroke} strokeWidth={2} />
            {["1  1", "2  4", "3  9", "4 16", "5 52"].map((t, i) => (
              <text key={i} x={278} y={50 + i * 23} fontFamily={FONTS.mono} fontSize={23} fill={i === 4 ? COLORS.peachText : COLORS.ink} fontWeight={i === 4 ? 700 : 500}>{t}</text>
            ))}
            <circle cx={334} cy={135} r={22} fill="none" stroke="#c0392b" strokeWidth={4} opacity={cp} />
            <text x={360} y={145} fontFamily={FONTS.sans} fontWeight={900} fontSize={22} fill="#c0392b" opacity={cp}>→25</text>
          </g>
        </>
      )}
      {kind === "grid" && (
        <>
          <rect x={30} y={20} width={250} height={132} rx={6} fill="#fff" stroke={COLORS.skyStroke} strokeWidth={3} />
          {[0, 1, 2, 3].map((r) => (
            <line key={r} x1={30} y1={53 + r * 33} x2={280} y2={53 + r * 33} stroke={COLORS.gridLine} strokeWidth={1.5} />
          ))}
          {[90, 170].map((x) => (
            <line key={x} x1={x} y1={20} x2={x} y2={152} stroke={COLORS.gridLine} strokeWidth={1.5} />
          ))}
          {["1", "2", "3"].map((t, i) => (
            <text key={i} x={50} y={81 + i * 33} fontFamily={FONTS.mono} fontSize={26} fontWeight={700} fill={COLORS.skyText}>{t}</text>
          ))}
          {["×", "+", "÷"].map((t, i) => (
            <text key={i} x={118} y={82 + i * 33} fontFamily={FONTS.mono} fontSize={30} fontWeight={700} fill={COLORS.ink}>{t}</text>
          ))}
          {["B1", "B3", "B5"].map((t, i) => (
            <text key={i} x={196} y={81 + i * 33} fontFamily={FONTS.mono} fontSize={24} fill={COLORS.ink}>{t}</text>
          ))}
          <g opacity={cp} transform={`translate(0 ${(1 - cp) * 20})`}>
            <text x={300} y={80} fontSize={64} fill={COLORS.skyStroke}>♪</text>
            <text x={350} y={124} fontSize={52} fill={COLORS.mintStroke}>♫</text>
          </g>
        </>
      )}
      {kind === "plug" && (
        <>
          <rect x={30} y={16} width={360} height={140} rx={8} fill={COLORS.neutralBg} stroke={COLORS.frameStroke} strokeWidth={2} />
          {Array.from({ length: 4 }).map((_, r) =>
            Array.from({ length: 8 }).map((__, c) => (
              <circle key={`${r}-${c}`} cx={66 + c * 41} cy={44 + r * 28} r={7} fill="#fff" stroke={COLORS.frameStroke} strokeWidth={2} />
            ))
          )}
          <path d={`M 66 44 C 120 ${10 + 30 * Math.sin(frame / 20)}, 200 140, 230 100`} stroke={COLORS.peachStroke} strokeWidth={5} fill="none" strokeLinecap="round" />
          <path d={`M 148 72 C 200 20, 280 40, ${312 + 41 * cp} ${128 - 84 * cp}`} stroke={COLORS.skyStroke} strokeWidth={6} fill="none" strokeLinecap="round" />
          <circle cx={312 + 41 * cp} cy={128 - 84 * cp} r={10} fill={COLORS.skyStroke} />
          <path d="M 107 128 C 160 160, 300 150, 353 72" stroke={COLORS.mintStroke} strokeWidth={5} fill="none" strokeLinecap="round" />
        </>
      )}
    </svg>
  );
};

const BTreeMiniDiagram: React.FC<{ frame: number; beat2Frame: number }> = ({
  frame,
  beat2Frame,
}) => {
  const l1 = interpolate(frame, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l2 = interpolate(frame, [18, 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l3 = interpolate(frame, [beat2Frame, beat2Frame + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <svg width={560} height={410} viewBox="0 0 560 410" fill="none">
      {/* Level labels */}
      <text x={14} y={62} fill={COLORS.muted} fontFamily={FONTS.mono} fontSize={16}>L1 Root</text>
      <text x={14} y={196} fill={COLORS.muted} fontFamily={FONTS.mono} fontSize={16}>L2 Branch</text>
      <text x={14} y={336} fill={COLORS.muted} fontFamily={FONTS.mono} fontSize={16}>L3 Leaf</text>

      {/* L1 -> L2 edges */}
      <g opacity={l2}>
        <path d="M 270 84 L 180 156" stroke={COLORS.skyStroke} strokeWidth={2.5} />
        <path d="M 330 84 L 420 156" stroke={COLORS.peachStroke} strokeWidth={3.2} />
      </g>

      {/* L2 -> L3 edges */}
      <g opacity={l3}>
        <path d="M 155 216 L 125 292" stroke={COLORS.neutralStroke} strokeWidth={2} />
        <path d="M 205 216 L 245 292" stroke={COLORS.neutralStroke} strokeWidth={2} />
        <path d="M 395 216 L 365 292" stroke={COLORS.neutralStroke} strokeWidth={2} />
        <path d="M 445 216 L 485 292" stroke={COLORS.mintStroke} strokeWidth={3.2} />
      </g>

      {/* Root Node */}
      <g opacity={l1}>
        <rect x={210} y={30} width={180} height={54} rx={8} fill={COLORS.peachBg} stroke={COLORS.peachStroke} strokeWidth={2.4} />
        <line x1={270} y1={30} x2={270} y2={84} stroke={COLORS.peachStroke} strokeWidth={1.6} />
        <line x1={330} y1={30} x2={330} y2={84} stroke={COLORS.peachStroke} strokeWidth={1.6} />
        <text x={240} y={63} textAnchor="middle" fill={COLORS.peachText} fontFamily={FONTS.mono} fontSize={18} fontWeight={600}>200</text>
        <text x={300} y={63} textAnchor="middle" fill={COLORS.peachText} fontFamily={FONTS.mono} fontSize={18} fontWeight={600}>500</text>
        <text x={360} y={63} textAnchor="middle" fill={COLORS.peachText} fontFamily={FONTS.mono} fontSize={18} fontWeight={600}>800</text>
      </g>

      {/* Branch Nodes */}
      <g opacity={l2}>
        <rect x={105} y={156} width={150} height={60} rx={8} fill={COLORS.skyBg} stroke={COLORS.skyStroke} strokeWidth={2} />
        <text x={180} y={193} textAnchor="middle" fill={COLORS.skyText} fontFamily={FONTS.mono} fontSize={17}>100 | 180</text>

        <rect x={345} y={156} width={150} height={60} rx={8} fill={COLORS.peachBg} stroke={COLORS.peachStroke} strokeWidth={2.5} />
        <text x={420} y={193} textAnchor="middle" fill={COLORS.peachText} fontFamily={FONTS.mono} fontSize={17} fontWeight={700}>600 | 750</text>
      </g>

      {/* Leaf Nodes + Linked List */}
      <g opacity={l3}>
        {[
          { x: 75, label: "001..100", hi: false },
          { x: 195, label: "101..200", hi: false },
          { x: 315, label: "501..750", hi: false },
          { x: 435, label: "751..999", hi: true },
        ].map((leaf, i) => (
          <g key={i}>
            <rect
              x={leaf.x}
              y={292}
              width={106}
              height={58}
              rx={8}
              fill={leaf.hi ? COLORS.mintBg : COLORS.white}
              stroke={leaf.hi ? COLORS.mintStroke : COLORS.frameStroke}
              strokeWidth={leaf.hi ? 2.8 : 1.8}
            />
            <text
              x={leaf.x + 53}
              y={327}
              textAnchor="middle"
              fill={leaf.hi ? COLORS.mintText : COLORS.ink}
              fontFamily={FONTS.mono}
              fontSize={14}
              fontWeight={leaf.hi ? 700 : 500}
            >
              {leaf.label}
            </text>
            {i < 3 && (
              <line
                x1={leaf.x + 106}
                y1={321}
                x2={leaf.x + 120}
                y2={321}
                stroke={COLORS.mintStroke}
                strokeWidth={2}
                strokeDasharray="3 2"
              />
            )}
          </g>
        ))}

        {/* Highlight Pill */}
        <rect x={140} y={368} width={310} height={34} rx={6} fill={COLORS.mintBg} stroke={COLORS.mintStroke} strokeWidth={1.6} />
        <text x={295} y={390} textAnchor="middle" fill={COLORS.mintText} fontFamily={FONTS.sans} fontWeight={700} fontSize={17}>
          深さ3段 = わずか3回の読込みで到達
        </text>
      </g>
    </svg>
  );
};

const CdnMapMiniDiagram: React.FC<{ frame: number; beat2Frame: number }> = ({
  frame,
  beat2Frame,
}) => {
  const originPop = interpolate(frame, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const edgesPop = interpolate(frame, [18, 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const usersPop = interpolate(frame, [beat2Frame, beat2Frame + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const edgeNodes = [
    { x: 115, y: 240, label: "東京 Edge", ms: "10ms" },
    { x: 280, y: 280, label: "シンガポール", ms: "14ms" },
    { x: 445, y: 240, label: "フランクフルト", ms: "12ms" },
  ];

  return (
    <svg width={560} height={410} viewBox="0 0 560 410" fill="none">
      {/* Subtle stylized globe grid */}
      <ellipse cx={280} cy={205} rx={240} ry={155} fill={COLORS.skyBg} fillOpacity={0.28} stroke={COLORS.skyStroke} strokeWidth={1.5} strokeDasharray="6 6" />
      <line x1={40} y1={205} x2={520} y2={205} stroke={COLORS.skyStroke} strokeWidth={1} strokeOpacity={0.4} />
      <ellipse cx={280} cy={205} rx={110} ry={155} stroke={COLORS.skyStroke} strokeWidth={1} strokeOpacity={0.4} />

      {/* Origin to Edge dashed replication lines */}
      <g opacity={edgesPop}>
        {edgeNodes.map((n, i) => (
          <line
            key={i}
            x1={280}
            y1={105}
            x2={n.x}
            y2={n.y - 26}
            stroke={COLORS.peachStroke}
            strokeWidth={2.5}
            strokeDasharray="7 5"
          />
        ))}
      </g>

      {/* Origin Server */}
      <g opacity={originPop}>
        <rect x={185} y={48} width={190} height={58} rx={10} fill={COLORS.peachBg} stroke={COLORS.peachStroke} strokeWidth={2.4} />
        <text x={280} y={74} textAnchor="middle" fill={COLORS.peachText} fontFamily={FONTS.sans} fontWeight={700} fontSize={19}>
          Origin Server
        </text>
        <text x={280} y={96} textAnchor="middle" fill={COLORS.muted} fontFamily={FONTS.mono} fontSize={14}>
          US-East (原本)
        </text>
      </g>

      {/* Edge PoP Nodes */}
      <g opacity={edgesPop}>
        {edgeNodes.map((n, i) => (
          <g key={i}>
            <rect x={n.x - 68} y={n.y - 26} width={136} height={54} rx={8} fill={COLORS.mintBg} stroke={COLORS.mintStroke} strokeWidth={2.2} />
            <text x={n.x} y={n.y - 2} textAnchor="middle" fill={COLORS.mintText} fontFamily={FONTS.sans} fontWeight={700} fontSize={16}>
              {n.label}
            </text>
            <text x={n.x} y={n.y + 19} textAnchor="middle" fill={COLORS.mintStroke} fontFamily={FONTS.mono} fontSize={14} fontWeight={700}>
              RTT {n.ms}
            </text>
          </g>
        ))}
      </g>

      {/* Bottom local user pill */}
      <g opacity={usersPop}>
        <rect x={100} y={356} width={360} height={38} rx={8} fill={COLORS.white} stroke={COLORS.skyStroke} strokeWidth={2} />
        <text x={280} y={381} textAnchor="middle" fill={COLORS.skyText} fontFamily={FONTS.sans} fontWeight={700} fontSize={18}>
          最寄りEdgeから配信 → 物理距離を1/18に短縮
        </text>
      </g>
    </svg>
  );
};

export const PioneerProfile: React.FC<Props> = ({ data, beat2Frame, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tone = TONES[data.tone ?? "peach"];

  const cardPop = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });

  return (
    <div
      style={{
        position: "absolute",
        top: 155,
        bottom: 165,
        left: 140,
        right: 140,
        display: "flex",
        gap: 36,
        alignItems: "stretch",
      }}
    >
      {/* Left Narrative Card */}
      <div
        style={{
          flex: 1.05,
          backgroundColor: COLORS.white,
          border: `2px solid ${tone.stroke}`,
          borderRadius: 14,
          padding: "32px 36px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 20,
          boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
          opacity: cardPop,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <span
            style={{
              backgroundColor: tone.bg,
              border: `1.5px solid ${tone.stroke}`,
              borderRadius: 6,
              padding: "6px 16px",
              fontFamily: FONTS.mono,
              fontSize: 20,
              fontWeight: 500,
              color: tone.text,
            }}
          >
            {data.yearBadge}
          </span>
          <span
            style={{
              fontFamily: FONTS.sans,
              fontSize: 21,
              color: COLORS.muted,
              fontWeight: 700,
            }}
          >
            {data.role}
          </span>
        </div>

        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 38,
            color: COLORS.ink,
            lineHeight: 1.25,
            wordBreak: "keep-all",
            overflowWrap: "anywhere",
          }}
        >
          {data.name}
        </div>

        <div style={{ height: 2, backgroundColor: COLORS.gridLine, width: "100%" }} />

        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {data.bullets.map((b, idx) => {
            const start = data.bulletsAt && data.bulletsAt[idx] !== undefined ? atFrame(narration ?? [], data.bulletsAt[idx], idx) + (idx === 0 ? 8 : 0) : idx === 2 ? beat2Frame : 10 + idx * 10;
            const p = spring({
              frame: Math.max(0, frame - start),
              fps,
              config: { damping: 16, stiffness: 130 },
            });
            return (
              <div
                key={idx}
                style={{
                  display: "flex",
                  alignItems: "flex-start",
                  gap: 14,
                  opacity: p,
                  transform: `translateX(${interpolate(p, [0, 1], [-10, 0])}px)`,
                }}
              >
                <span
                  style={{
                    width: 12,
                    height: 12,
                    marginTop: 10,
                    backgroundColor: tone.stroke,
                    flexShrink: 0,
                  }}
                />
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 30,
                    color: COLORS.ink,
                    lineHeight: 1.48,
                    wordBreak: "keep-all",
                    overflowWrap: "anywhere",
                  }}
                >
                  {b}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Right Custom Composite SVG Mini-Diagram */}
      <div
        style={{
          flex: 0.95,
          backgroundColor: COLORS.white,
          border: `2px solid ${COLORS.frameStroke}`,
          borderRadius: 14,
          padding: "24px 24px 18px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "space-between",
          boxShadow: "0 4px 0 rgba(42, 39, 36, 0.08)",
          opacity: cardPop,
        }}
      >
        <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center" }}>
          {data.diagramType === "btree_diagram" ? (
            <BTreeMiniDiagram frame={frame} beat2Frame={beat2Frame} />
          ) : data.diagramType !== "cdn_map" ? (
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
              {data.icon && <IconArt kind={data.icon} frame={frame} fps={fps} cue={data.iconAt !== undefined ? atFrame(narration ?? [], data.iconAt, 0) + 6 : 99999} />}
              <ArtifactPanel lines={data.artifact?.lines ?? [data.yearBadge, "↓", data.name]} at={data.artifact?.at} narration={narration ?? []} frame={frame} fps={fps} />
            </div>
          ) : (
            <CdnMapMiniDiagram frame={frame} beat2Frame={beat2Frame} />
          )}
        </div>
        <div
          style={{
            fontFamily: FONTS.sans,
            fontWeight: 700,
            fontSize: 20,
            color: COLORS.muted,
            textAlign: "center",
          }}
        >
          {data.diagramCaption}
        </div>
      </div>
    </div>
  );
};
