import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

// サムネ: 左に大きな文字、右に Blender の実験3枚
export const Thumb: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(160deg, #fff6e6 0%, #f1e2c7 100%)", fontFamily: "'Noto Sans JP', sans-serif" }}>
    {[["eggs/f0560.png", 690, 20], ["tilt/f0430.png", 890, 60], ["ballstack/f0302.png", 1090, 20]].map(([src, x, y], i) => (
      <div key={i} style={{ position: "absolute", left: x as number, top: y as number, width: 200, height: 640, borderRadius: 18, overflow: "hidden", border: "6px solid #fff",
        boxShadow: "0 10px 30px rgba(0,0,0,0.3)", transform: `rotate(${(i - 1) * 3}deg)` }}>
        <Img src={staticFile(src as string)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
    ))}
    <Img src={staticFile("chars/zundamon-ahiru/alert.png")} style={{ position: "absolute", left: 380, top: 330, height: 400, filter: "drop-shadow(0 8px 10px rgba(0,0,0,0.3))" }} />
    <div style={{ position: "absolute", left: 50, top: 70, width: 640 }}>
      <div style={{ fontSize: 66, fontWeight: 900, color: "#26231f", lineHeight: 1.25 }}>卵4個に本<span style={{ color: "#e8742a" }}>18冊</span>！？</div>
      <div style={{ fontSize: 66, fontWeight: 900, color: "#26231f", lineHeight: 1.25, marginTop: 10 }}>20cmで<span style={{ color: "#d6402f" }}>天井</span>まで？</div>
      <div style={{ marginTop: 40, display: "inline-block", fontSize: 52, fontWeight: 900, color: "#fff", background: "#e8742a", padding: "10px 26px", borderRadius: 18 }}>物理クイズ3連発</div>
      
    </div>
  </AbsoluteFill>
);
