import React from "react";
import { AbsoluteFill, Img } from "remotion";
import { Character } from "../common/Character";
import { AppIcon } from "../common/parts";
import { TimedLine } from "../common/timeline";
import { ASSET, C, FONT, GRAD, SHADOW } from "./theme";

// YouTube サムネイル（1280×720）。npx remotion still codex-guide-thumb out/codex-guide-thumb.png --frame=10（frame 0 はまばたき中）
const POSE: TimedLine[] = [
  { who: "zundamon", face: "explain", text: "", index: 0, from: 0, duration: 1, end: 1 },
  { who: "metan", face: "normal", text: "", index: 1, from: 0, duration: 1, end: 1 },
];

export const CodexGuideThumb: React.FC = () => (
  <AbsoluteFill style={{ background: `linear-gradient(135deg, #ffffff 0%, ${C.pale} 100%)`, overflow: "hidden" }}>
    {/* 右：公式の CLI 画面 */}
    <div style={{ position: "absolute", right: -60, top: 70, width: 760, height: 476, borderRadius: 24, overflow: "hidden", boxShadow: SHADOW, transform: "rotate(4deg)", border: "8px solid #fff" }}>
      <Img src={ASSET("media/splash.png")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </div>
    {/* 左：タイトル */}
    <div style={{ position: "absolute", left: 56, top: 50 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
        <AppIcon icon="openai" color="#000" size={92} />
        <div style={{ background: C.deep, color: C.light, fontFamily: FONT, fontWeight: 900, fontSize: 40, padding: "6px 22px 10px", borderRadius: 14 }}>完全版</div>
      </div>
      <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 150, color: C.ink, lineHeight: 1.0, marginTop: 18, WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" }}>Codex</div>
      <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 88, color: C.ink, lineHeight: 1.1, WebkitTextStroke: "12px #fff", paintOrder: "stroke fill" }}>の使い方</div>
      <div style={{ display: "inline-block", marginTop: 18, background: GRAD, color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 64, padding: "6px 28px 12px", borderRadius: 18, boxShadow: SHADOW }}>
        ぜんぶ解説
      </div>
    </div>
    {/* キャラクター */}
    <Character id="metan" lines={POSE} envelope={[]} dimInactive={1} layout={{ x: 640, feetY: 980, scale: 0.42, flip: false }} />
    <Character id="zundamon" lines={POSE} envelope={[]} dimInactive={1} layout={{ x: 1110, feetY: 960, scale: 0.46, flip: true }} />
  </AbsoluteFill>
);
