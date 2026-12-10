import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

// サムネ: 左に大きな文字、右に Blender の実験3枚
export const Thumb: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(160deg, #fff6e6 0%, #f1e2c7 100%)", fontFamily: "'Noto Sans JP', sans-serif" }}>
    {[["coins/f0640.png", 690, 20], ["polygon/f0300.png", 890, 60], ["eggspin/f0470.png", 1090, 20]].map(([src, x, y], i) => (
      <div key={i} style={{ position: "absolute", left: x as number, top: y as number, width: 200, height: 640, borderRadius: 18, overflow: "hidden", border: "6px solid #fff",
        boxShadow: "0 10px 30px rgba(0,0,0,0.3)", transform: `rotate(${(i - 1) * 3}deg)` }}>
        <Img src={staticFile(src as string)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
    ))}
    <div style={{ position: "absolute", left: 50, top: 90, width: 640 }}>
      <div style={{ fontSize: 64, fontWeight: 900, color: "#26231f", lineHeight: 1.25 }}>本を引くのに<br />10円玉<span style={{ color: "#e8742a" }}>70枚</span></div>
      <div style={{ fontSize: 64, fontWeight: 900, color: "#26231f", lineHeight: 1.25, marginTop: 10 }}>車輪なら<span style={{ color: "#2e9e5b" }}>4枚</span>？</div>
      <div style={{ marginTop: 40, display: "inline-block", fontSize: 50, fontWeight: 900, color: "#fff", background: "#e8742a", padding: "10px 26px", borderRadius: 18 }}>すべる・転がる・回る</div>
      <div style={{ marginTop: 18, fontSize: 40, fontWeight: 900, color: "#6b645a" }}>摩擦の物理を3DCGで実験</div>
    </div>
  </AbsoluteFill>
);
