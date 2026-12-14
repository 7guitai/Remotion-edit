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
type Sec = { k: number; n: number; add: number; t: number };
const SECS = tl.secs as Sec[];
const SLOW = (tl as any).slow as [number, number][];
const T_ANS = tl.t_ans as number;
const T_OVER = (tl as any).t_over as number;

const secAt = (t: number) => SECS.reduce((k, s, i) => (t >= s.t ? i : k), 0);

const Header: React.FC<{ t: number }> = ({ t }) => {
  const i = secAt(t);
  const s = SECS[i];
  const pop = interpolate(t, [s.t, s.t + 0.08, s.t + 0.22], [1.35, 1.08, 1], clamp);
  const over = t >= T_OVER;
  const col = over ? RED : YELLOW;
  const bo = interpolate(t, [T_OVER, T_OVER + 0.12], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", top: 190, left: 30, right: 30, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 54, fontWeight: 700 }}>ビー玉が1秒ごとに2倍</div>
      <div style={{ fontSize: 62, fontWeight: 900 }}>何秒でコップからあふれる？</div>
      <div style={{ position: "relative", height: 170, marginTop: 4, display: "flex", justifyContent: "center", alignItems: "baseline", gap: 26 }}>
        <div style={{ fontSize: 84, fontWeight: 900, color: "#fff", fontVariantNumeric: "tabular-nums" }}>
          {s.k}<span style={{ fontSize: 54 }}>秒</span>
        </div>
        <div style={{ fontSize: 150, fontWeight: 900, color: col, lineHeight: 1.1, transform: `scale(${pop})`, fontVariantNumeric: "tabular-nums" }}>
          {s.n}<span style={{ fontSize: 80 }}>個</span>
        </div>
      </div>
      {i > 0 && t < s.t + 0.7 && t < T_ANS - 0.05 && (
        <div style={{ fontSize: 46, fontWeight: 900, color: "#fff", opacity: interpolate(t, [s.t, s.t + 0.1, s.t + 0.5, s.t + 0.7], [0, 1, 1, 0], clamp) }}>
          +{s.add}個
        </div>
      )}
      {over && t < T_ANS && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 420, fontSize: 110, fontWeight: 900, color: RED, opacity: bo,
          transform: `scale(${1.4 - 0.4 * bo}) rotate(-6deg)` }}>あふれた！</div>
      )}
    </div>
  );
};

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [T_ANS, T_ANS + 0.25], [0, 1], clamp);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 600, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.8)", borderRadius: 34, padding: "22px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 96, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>7秒であふれた！</div>
      <div style={{ fontSize: 40, fontWeight: 700, marginTop: 6 }}>1秒前（64個）は まだ6割ちょっと</div>
    </div>
  );
};

const Slow: React.FC<{ t: number }> = ({ t }) => {
  const w = SLOW.find(([a, b]) => t >= a && t < b);
  if (!w) return null;
  const o = Math.min(interpolate(t, [w[0], w[0] + 0.15], [0, 1], clamp), interpolate(t, [w[1] - 0.2, w[1]], [1, 0], clamp));
  return (
    <div style={{ position: "absolute", right: 46, top: 600, opacity: o, fontFamily: FONT, fontSize: 44, fontWeight: 900, color: "#fff",
      background: "rgba(0,0,0,0.5)", border: "3px solid #fff", borderRadius: 14, padding: "4px 18px", textShadow: SHADOW }}>スロー</div>
  );
};

export const MarblesShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 36%)" }} />
      <Header t={t} />
      <Slow t={t} />
      <Answer t={t} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
