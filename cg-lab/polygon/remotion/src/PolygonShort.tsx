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
const SIDES = tl.sides as number[];
const LAND = tl.t_land as number[];
const ROLLS = tl.rolls as boolean[];
const TEND = tl.t_end as (number | null)[];
const T_ANS = (TEND[TEND.length - 1] as number) + 0.35;

const Shape: React.FC<{ n: number; size: number; col: string }> = ({ n, size, col }) => {
  if (n === 0) return <circle cx={size / 2} cy={size / 2} r={size * 0.42} fill="none" stroke={col} strokeWidth={5} />;
  const pts = Array.from({ length: n }, (_, k) => {
    const a = -Math.PI / 2 + Math.PI / n + (2 * Math.PI * k) / n + Math.PI;
    return `${size / 2 + Math.cos(a) * size * 0.42},${size / 2 + Math.sin(a) * size * 0.42}`;
  }).join(" ");
  return <polygon points={pts} fill="none" stroke={col} strokeWidth={5} strokeLinejoin="round" />;
};

const Header: React.FC<{ t: number }> = ({ t }) => {
  const ans = t >= T_ANS;
  return (
    <div style={{ position: "absolute", top: 200, left: 40, right: 40, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 50, fontWeight: 700 }}>傾き<span style={{ color: YELLOW }}>12°</span>の坂。</div>
      <div style={{ fontSize: 66, fontWeight: 900, marginTop: 4 }}>何角形から、ひとりでに転がる？</div>
      <div style={{ display: "flex", justifyContent: "center", gap: 10, marginTop: 26 }}>
        {SIDES.map((n, i) => {
          const landed = t >= LAND[i] + 0.15;
          const judged = t >= LAND[i] + (ROLLS[i] ? 0.9 : 1.1);
          const cur = landed && (i === SIDES.length - 1 || t < LAND[i + 1]);
          const col = !landed ? "rgba(255,255,255,0.45)" : judged ? (ROLLS[i] ? GREEN : RED) : "#fff";
          const hl = ans && n === 16;
          return (
            <div key={i} style={{ width: 104, padding: "8px 0 6px", borderRadius: 18, background: cur || hl ? "rgba(0,0,0,0.6)" : "rgba(0,0,0,0.38)",
              border: `3px solid ${hl ? GREEN : cur ? "#fff" : "transparent"}`, transform: `scale(${cur ? 1.08 : 1})` }}>
              <svg width={60} height={60}><Shape n={n} size={60} col={col} /></svg>
              <div style={{ fontSize: 30, fontWeight: 900, color: col, lineHeight: 1.1 }}>{n === 0 ? "円" : n}</div>
              <div style={{ fontSize: 34, fontWeight: 900, height: 40, color: col }}>{judged ? (ROLLS[i] ? "○" : "×") : ""}</div>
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
    <div style={{ position: "absolute", left: 70, right: 70, top: 760, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.78)", borderRadius: 34, padding: "26px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 46, fontWeight: 700 }}>答え</div>
      <div style={{ fontSize: 96, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>16角形から</div>
      <div style={{ fontSize: 38, fontWeight: 700, marginTop: 8 }}>180° ÷ 16 = 11.25° ＜ 12°</div>
      <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.85, marginTop: 6 }}>角が低くなるほど、坂に負けて転がり出す</div>
    </div>
  );
};

export const PolygonShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 30%)" }} />
      <Header t={t} />
      <Answer t={t} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
