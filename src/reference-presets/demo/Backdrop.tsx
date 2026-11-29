import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

// デモ用の自作背景とキャラクター（CSS の図形のみ。外部素材・参考動画の画像は使わない）
const PALETTES = [
  { sky: ["#8fb8de", "#d9e8f5"], ground: "#6d8f5e", body: "#f2a65a", rain: true },
  { sky: ["#f5d0a9", "#fbeee0"], ground: "#c9a27e", body: "#5a8fd8", rain: false },
  { sky: ["#bfe3c6", "#f1faf2"], ground: "#7fb27f", body: "#e2504c", rain: false },
];

export const Backdrop: React.FC<{ palette: number }> = ({ palette }) => {
  const p = PALETTES[palette % PALETTES.length];
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `linear-gradient(${p.sky[0]}, ${p.sky[1]})` }}>
      {/* 遠景の丘 */}
      <div style={{ position: "absolute", left: "-20%", right: "-20%", top: "58%", height: "30%", borderRadius: "50%", background: p.ground, opacity: 0.55 }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: "66%", bottom: 0, background: p.ground }} />
      {/* 建物のシルエット */}
      {[0.08, 0.26, 0.7, 0.86].map((x, i) => (
        <div key={i} style={{ position: "absolute", left: `${x * 100}%`, width: "12%", top: `${38 + (i % 2) * 8}%`, bottom: "34%", background: "rgba(255,255,255,0.45)", borderRadius: 12 }} />
      ))}
      <Character color={p.body} />
      {p.rain
        ? Array.from({ length: 40 }).map((_, i) => {
            const x = (i * 97) % 100;
            const y = ((i * 53 + frame * 9) % 120) - 10;
            return <div key={i} style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: 4, height: 50, background: "rgba(255,255,255,0.7)", transform: "rotate(12deg)" }} />;
          })
        : null}
    </AbsoluteFill>
  );
};

const Character: React.FC<{ color: string }> = ({ color }) => (
  <div style={{ position: "absolute", left: "50%", top: "36%", transform: "translateX(-50%)", width: 420, height: 560 }}>
    <div style={{ position: "absolute", left: 60, right: 60, top: 230, bottom: 0, background: color, borderRadius: "160px 160px 40px 40px" }} />
    <div style={{ position: "absolute", left: 70, width: 280, top: 0, height: 280, background: "#ffe3c8", borderRadius: "50%", border: "8px solid #3a3a3a" }}>
      <div style={{ position: "absolute", left: 70, top: 120, width: 26, height: 34, background: "#3a3a3a", borderRadius: "50%" }} />
      <div style={{ position: "absolute", right: 70, top: 120, width: 26, height: 34, background: "#3a3a3a", borderRadius: "50%" }} />
      <div style={{ position: "absolute", left: 110, top: 190, width: 60, height: 22, borderBottom: "7px solid #3a3a3a", borderRadius: "0 0 40px 40px" }} />
      <div style={{ position: "absolute", left: 40, top: 165, width: 40, height: 22, background: "#ffb3a7", borderRadius: "50%", opacity: 0.8 }} />
      <div style={{ position: "absolute", right: 40, top: 165, width: 40, height: 22, background: "#ffb3a7", borderRadius: "50%", opacity: 0.8 }} />
    </div>
  </div>
);
