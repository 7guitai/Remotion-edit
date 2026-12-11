import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import tl from "../../data/timeline.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.35)";
const YELLOW = "#ffd21f", RED = "#ff5a4f", GREEN = "#5fe07a";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type It = { name: string; deg: number; t_rel: number; t_hit: number };
const ITEMS = tl.items as It[];
const TH = tl.theta as number[];
const T_ANS = tl.t_ans as number;

const Header: React.FC<{ t: number; f: number }> = ({ t, f }) => {
  const th = TH[Math.min(TH.length - 1, f)];
  const last = ITEMS.filter((it) => t < it.t_rel).length;
  return (
    <div style={{ position: "absolute", top: 190, left: 30, right: 30, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 50, fontWeight: 700 }}>板をだんだん傾けると…</div>
      <div style={{ fontSize: 64, fontWeight: 900, marginTop: 2 }}>最後まで残るのはどれ？</div>
      <div style={{ fontSize: 120, fontWeight: 900, color: YELLOW, lineHeight: 1.1, marginTop: 8, fontVariantNumeric: "tabular-nums" }}>
        {th.toFixed(1)}°
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1410, display: "flex", justifyContent: "center", gap: 14 }}>
        {ITEMS.map((it, i) => {
          const slid = t >= it.t_rel;
          const p = interpolate(t, [it.t_rel, it.t_rel + 0.25], [0, 1], clamp);
          const win = t >= T_ANS && i === ITEMS.length - 1;
          const col = win ? GREEN : slid ? RED : "#fff";
          return (
            <div key={i} style={{ width: 228, padding: "10px 0 8px", borderRadius: 20, background: slid ? "rgba(60,0,0,0.55)" : "rgba(0,0,0,0.42)",
              border: `3px solid ${win ? GREEN : slid ? RED : "rgba(255,255,255,0.5)"}`, transform: `scale(${1 + 0.12 * Math.sin(p * Math.PI)})` }}>
              <div style={{ fontSize: 40, fontWeight: 900, color: col }}>{it.name}</div>
              <div style={{ fontSize: 46, fontWeight: 900, height: 56, color: col }}>
                {slid ? `${it.deg}°` : last === 1 && !slid ? "耐える" : "…"}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [T_ANS, T_ANS + 0.25], [0, 1], clamp);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 600, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.8)", borderRadius: 34, padding: "24px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 44, fontWeight: 700 }}>最後まで残ったのは</div>
      <div style={{ fontSize: 100, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>消しゴム</div>
      <div style={{ fontSize: 38, fontWeight: 700, marginTop: 6 }}>37°まで耐えた（ゴムは摩擦が大きい）</div>
    </div>
  );
};

export const TiltShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 36%)" }} />
      <Header t={t} f={frame} />
      <Answer t={t} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
