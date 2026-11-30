import React from "react";
import { AbsoluteFill } from "remotion";
import { Character } from "../common/Character";
import { TimedLine } from "../common/timeline";
import { Glasses } from "./scenes";
import { C, FONT, SHADOW } from "./theme";

// サムネイル（1280×720）：案Bの「3択比較型」を明るい配色で
const POSE: TimedLine[] = [
  { who: "zundamon", face: "explain", text: "", index: 0, from: 0, duration: 1, end: 1 },
  { who: "metan", face: "think", text: "", index: 1, from: 0, duration: 1, end: 1 },
];
const COLS = [
  { p: "5万円", n: "Meta Glasses", c: C.green, props: { camera: true, frame: "round" as const } },
  { p: "8万円", n: "Ray-Ban Meta", c: C.green, props: { camera: true } },
  { p: "10万円", n: "Even G2", c: C.teal, props: { hud: "翻訳", frame: "slim" as const } },
];

export const SmartGlassesThumb: React.FC = () => (
  <AbsoluteFill style={{ background: `linear-gradient(135deg, #ffffff 0%, ${C.pale} 100%)`, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: 0, top: 24, width: 1280, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 92, color: C.ink, WebkitTextStroke: "12px #fff", paintOrder: "stroke fill" }}>
      2026年 AIメガネ <span style={{ color: C.red }}>どれ買う？</span>
    </div>
    <div style={{ position: "absolute", left: 40, top: 170, width: 860, display: "flex", gap: 18 }}>
      {COLS.map((c) => (
        <div key={c.n} style={{ flex: 1, background: "#fff", borderRadius: 24, boxShadow: SHADOW, border: `6px solid ${c.c}`, padding: "16px 8px 18px", textAlign: "center" }}>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 56, color: C.red }}>{c.p}</div>
          <Glasses width={240} {...c.props} />
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 30, color: C.ink, whiteSpace: "nowrap" }}>{c.n}</div>
        </div>
      ))}
    </div>
    <div style={{ position: "absolute", left: 40, top: 520, background: C.deep, color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 62, padding: "8px 30px 14px", borderRadius: 20, boxShadow: SHADOW }}>
      買う前に知る <span style={{ color: "#ffd24a" }}>5つの罠</span>
    </div>
    <Character id="metan" lines={POSE} envelope={[]} dimInactive={1} layout={{ x: 990, feetY: 1060, scale: 0.36, flip: false }} />
    <Character id="zundamon" lines={POSE} envelope={[]} dimInactive={1} layout={{ x: 1175, feetY: 1010, scale: 0.4, flip: true }} />
  </AbsoluteFill>
);
