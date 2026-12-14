import React from "react";
import { spring, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { NarrationChunk } from "../types";
import { COLORS, FONTS } from "../theme";
import { atFrame } from "./ChunkTemplates";

// A node: [id, x (0..1), level (0..)]; label defaults to id
export type TreeNode = { id: string; x: number; y: number; label?: string };
export interface TreeState {
  nodes: TreeNode[];
  edges: [string, string][];
  hi?: string[]; dim?: string[]; done?: string[]; path?: string[];
  label?: string;
}
export interface TreeDiagramData {
  title?: string;
  caption?: string;
  states: TreeState[];
  stepsAt?: number[];
  per?: number;
  levelGap?: number;
  nodeSize?: number;
}

const X0 = 360, X1 = 1560, Y0 = 400;

export const TreeDiagram: React.FC<{ data: TreeDiagramData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const per = data.per ?? 45;
  const lg = data.levelGap ?? 150;
  const R = data.nodeSize ?? 54;
  const starts = data.states.map((_, k) => {
    if (!data.stepsAt) return 6 + k * per;
    const c = data.stepsAt[Math.min(k, data.stepsAt.length - 1)];
    const dup = data.stepsAt.slice(0, k).filter((x) => x === c).length;
    return atFrame(narration, c, 0) + dup * per;
  });
  const k = Math.max(0, starts.filter((f) => frame >= f).length - 1);
  const cur = data.states[k];
  const prev = k > 0 ? data.states[k - 1] : null;
  const t = spring({ frame: Math.max(0, frame - starts[k]), fps, config: { damping: 16, stiffness: 120 } });
  const enter = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 15, stiffness: 140 } });
  const pos = (n: TreeNode) => ({ x: X0 + n.x * (X1 - X0), y: Y0 + n.y * lg });
  const P: Record<string, { x: number; y: number; s: number }> = {};
  cur.nodes.forEach((n) => {
    const p1 = pos(n);
    const pn = prev?.nodes.find((m) => m.id === n.id);
    if (pn) {
      const p0 = pos(pn);
      P[n.id] = { x: p0.x + (p1.x - p0.x) * t, y: p0.y + (p1.y - p0.y) * t, s: 1 };
    } else {
      P[n.id] = { ...p1, s: k === 0 ? enter : t };
    }
  });
  const has = (arr: string[] | undefined, id: string) => !!arr && arr.includes(id);
  const onPath = (a: string, b: string) => {
    const p = cur.path ?? [];
    const i = p.indexOf(a), j = p.indexOf(b);
    return i >= 0 && j >= 0 && Math.abs(i - j) === 1;
  };
  const labelOp = interpolate(frame - starts[k], [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      {data.title && <div style={{ position: "absolute", top: 210, left: 0, right: 0, textAlign: "center", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 34, color: COLORS.muted, opacity: enter }}>{data.title}</div>}
      {cur.label && <div style={{ position: "absolute", top: 262, left: 0, right: 0, textAlign: "center", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 32, color: COLORS.peachText, opacity: labelOp }}>{cur.label}</div>}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {cur.edges.map(([a, b], i) => {
          const A = P[a], B = P[b];
          if (!A || !B) return null;
          const s = Math.min(A.s, B.s);
          const hot = onPath(a, b);
          const dim = has(cur.dim, a) || has(cur.dim, b);
          return <line key={i} x1={A.x} y1={A.y} x2={A.x + (B.x - A.x) * s} y2={A.y + (B.y - A.y) * s} stroke={hot ? COLORS.peachStroke : COLORS.frameStroke} strokeWidth={hot ? 6 : 3} opacity={dim ? 0.3 : 1} strokeLinecap="round" />;
        })}
      </svg>
      {cur.nodes.map((n) => {
        const p = P[n.id];
        const hi = has(cur.hi, n.id), done = has(cur.done, n.id), dim = has(cur.dim, n.id);
        const bg = hi ? COLORS.peachBg : done ? COLORS.mintBg : COLORS.white;
        const bd = hi ? COLORS.peachStroke : done ? COLORS.mintStroke : COLORS.frameStroke;
        const lift = hi ? -8 : 0;
        return (
          <div key={n.id} style={{ position: "absolute", left: p.x - R, top: p.y - R + lift, width: R * 2, height: R * 2, borderRadius: R, background: bg, border: `4px solid ${bd}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONTS.mono, fontWeight: 700, fontSize: R * 0.8, color: COLORS.ink, opacity: (dim ? 0.35 : 1) * Math.min(1, p.s * 1.2), transform: `scale(${0.6 + 0.4 * Math.min(1, p.s)})` }}>
            {n.label ?? n.id}
          </div>
        );
      })}
      {data.caption && <div style={{ position: "absolute", top: 840, left: 0, right: 0, textAlign: "center", opacity: enter }}><span style={{ display: "inline-block", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 28, color: COLORS.ink, background: COLORS.white, border: `2px solid ${COLORS.frameStroke}`, borderRadius: 10, padding: "6px 22px" }}>{data.caption}</span></div>}
    </div>
  );
};
