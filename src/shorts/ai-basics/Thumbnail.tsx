import React from "react";
import { AbsoluteFill } from "remotion";
import { Character } from "../common/Character";
import { TimedLine } from "../common/timeline";
import { AiBadge } from "./Short";
import { C, FONT, GRAD, SHADOW } from "./theme";

// YouTube サムネイル（1280×720）。npx remotion still ai-basics-thumb out/ai-basics-thumb.png --frame=10
const POSE: TimedLine[] = [
  { who: "zundamon", face: "explain", text: "", index: 0, from: 0, duration: 1, end: 1 },
  { who: "metan", face: "think", text: "", index: 1, from: 0, duration: 1, end: 1 },
];

const WORDS = ["文章", "画像", "翻訳", "コード", "要約"];

export const AiBasicsThumb: React.FC = () => (
  <AbsoluteFill style={{ background: `linear-gradient(135deg, #ffffff 0%, ${C.pale} 100%)`, overflow: "hidden" }}>
    <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(46,156,98,0.12) 2px, transparent 2px)", backgroundSize: "100% 48px" }} />
    <div style={{ position: "absolute", left: 60, top: 46 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <AiBadge size={84} />
        <div style={{ background: C.deep, color: C.light, fontFamily: FONT, fontWeight: 900, fontSize: 42, padding: "6px 22px 10px", borderRadius: 14 }}>超入門</div>
      </div>
      <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 52, color: C.sub, marginTop: 20 }}>今さら聞けない</div>
      <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 168, color: C.ink, lineHeight: 1.0, WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" }}>
        <span style={{ background: `linear-gradient(transparent 62%, ${C.lemon} 62%)` }}>生成AI</span>
      </div>
      <div style={{ display: "inline-block", marginTop: 22, background: GRAD, color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 60, padding: "6px 28px 12px", borderRadius: 18, boxShadow: SHADOW }}>
        ってなに？
      </div>
    </div>
    <div style={{ position: "absolute", left: 760, top: 40, display: "flex", flexWrap: "wrap", gap: 12, width: 480 }}>
      {WORDS.map((w, i) => (
        <div key={w} style={{ background: "#fff", borderRadius: 999, padding: "6px 22px 10px", fontFamily: FONT, fontWeight: 900, fontSize: 34, color: C.green, boxShadow: SHADOW, transform: `rotate(${(i % 2 ? 1 : -1) * 4}deg)` }}>
          {w}
        </div>
      ))}
    </div>
    <Character id="metan" lines={POSE} envelope={[]} dimInactive={1} layout={{ x: 820, feetY: 1010, scale: 0.4, flip: false }} />
    <Character id="zundamon" lines={POSE} envelope={[]} dimInactive={1} layout={{ x: 1120, feetY: 960, scale: 0.46, flip: true }} />
  </AbsoluteFill>
);
