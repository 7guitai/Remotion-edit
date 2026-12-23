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
const T2 = tl.t2 as number, T_ANS = tl.t_ans as number, T_COL = tl.t_collapse as number;
const FL = tl.flat_land as number[], AL = tl.acc_land as number[];

const count = (t: number) => (t < T2 ? FL.filter((x) => t >= x).length : AL.filter((x) => t >= x).length);
const lastLand = (t: number) => {
  const arr = (t < T2 ? FL : AL).filter((x) => t >= x);
  return arr.length ? arr[arr.length - 1] : -9;
};

const Header: React.FC<{ t: number }> = ({ t }) => {
  const n = count(t);
  const ll = lastLand(t);
  const pop = interpolate(t, [ll, ll + 0.06, ll + 0.18], [1.18, 1.05, 1], clamp);
  const fail = t < T2 && t >= T_COL;
  const col = fail ? RED : t >= T_ANS ? GREEN : YELLOW;
  const kind = t < T2 ? "平らな紙" : "じゃばら折り";
  const kp = interpolate(t, [t < T2 ? 0 : T2, (t < T2 ? 0 : T2) + 0.2], [0, 1], clamp);
  const fo = interpolate(t, [T_COL, T_COL + 0.12], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", top: 190, left: 30, right: 30, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 54, fontWeight: 700 }}>紙1枚の橋に</div>
      <div style={{ fontSize: 66, fontWeight: 900 }}>10円玉は何枚のせられる？</div>
      <div style={{ display: "inline-block", marginTop: 14, padding: "4px 26px", borderRadius: 16, fontSize: 44, fontWeight: 900, opacity: kp,
        transform: `scale(${0.8 + 0.2 * kp})`, background: t < T2 ? "rgba(0,0,0,0.45)" : "rgba(30,60,120,0.6)", border: "3px solid rgba(255,255,255,0.7)" }}>{kind}</div>
      <div style={{ fontSize: 150, fontWeight: 900, color: col, lineHeight: 1.1, transform: `scale(${pop})`, fontVariantNumeric: "tabular-nums" }}>
        {n}<span style={{ fontSize: 90 }}>枚</span>
      </div>
      {fail && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 560, fontSize: 92, fontWeight: 900, color: RED, opacity: fo,
          transform: `scale(${1.4 - 0.4 * fo}) rotate(-6deg)` }}>2枚目でグシャッ！</div>
      )}
    </div>
  );
};

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [T_ANS, T_ANS + 0.25], [0, 1], clamp);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 1250, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.8)", borderRadius: 34, padding: "22px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 88, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>100枚でも平気！</div>
      <div style={{ fontSize: 40, fontWeight: 700, marginTop: 6 }}>同じ紙1枚なのに、折るだけで100倍</div>
    </div>
  );
};

export const PaperShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 36%)" }} />
      <Header t={t} />
      <Answer t={t} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
