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
type St = { n: number; t0: number; t_taut: number; t_break: number | null; t_table: number | null };
const SLOW = (tl as any).slow as [number, number][];
const ST = tl.stages as St[];
const T_ANS = tl.t_ans as number;

const stageAt = (t: number) => ST.reduce((k, s, i) => (t >= s.t0 ? i : k), 0);

const Header: React.FC<{ t: number }> = ({ t }) => {
  const i = stageAt(t);
  const s = ST[i];
  const pop = interpolate(t, [s.t0, s.t0 + 0.08, s.t0 + 0.22], [1.35, 1.08, 1], clamp);
  const broke = s.t_break !== null && t >= s.t_break;
  const bo = s.t_break !== null ? interpolate(t, [s.t_break, s.t_break + 0.12], [0, 1], clamp) : 0;
  const col = broke ? RED : i === ST.length - 1 && t >= T_ANS ? GREEN : YELLOW;
  return (
    <div style={{ position: "absolute", top: 190, left: 30, right: 30, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 54, fontWeight: 700 }}>輪ゴム何本で</div>
      <div style={{ fontSize: 66, fontWeight: 900, marginTop: 0 }}>落ちる1kgを止められる？</div>
      <div style={{ position: "relative", height: 170, marginTop: 4 }}>
        <div style={{ fontSize: 150, fontWeight: 900, color: col, lineHeight: 1.1, transform: `scale(${pop})`, fontVariantNumeric: "tabular-nums" }}>
          {s.n}<span style={{ fontSize: 90 }}>本</span>
        </div>
        {broke && (
          <div style={{ position: "absolute", left: 0, right: 0, top: 560, fontSize: 96, fontWeight: 900, color: RED, opacity: bo, lineHeight: 1.05,
            transform: `scale(${1.4 - 0.4 * bo}) rotate(-6deg)` }}>ブチッ！</div>
        )}
      </div>
    </div>
  );
};

const Chips: React.FC<{ t: number }> = ({ t }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: 545, display: "flex", justifyContent: "center", gap: 10, fontFamily: FONT }}>
    {ST.map((s, i) => {
      if (t < s.t0) return null;
      const broke = s.t_break !== null && t >= s.t_break;
      const ok = s.t_break === null && t >= T_ANS;
      const c = broke ? RED : ok ? GREEN : "#fff";
      const p = interpolate(t, [s.t0, s.t0 + 0.2], [0, 1], clamp);
      return (
        <div key={i} style={{ width: 150, padding: "4px 0 2px", borderRadius: 14, display: "flex", justifyContent: "center", gap: 6, textAlign: "center", opacity: p,
          background: broke ? "rgba(60,0,0,0.55)" : ok ? "rgba(0,50,10,0.55)" : "rgba(0,0,0,0.42)", border: `3px solid ${broke ? RED : ok ? GREEN : "rgba(255,255,255,0.5)"}` }}>
          <div style={{ fontSize: 32, fontWeight: 900, color: c, textShadow: SHADOW }}>{s.n}本</div>
          <div style={{ fontSize: 32, fontWeight: 900, color: c }}>{broke ? "×" : ok ? "○" : "…"}</div>
        </div>
      );
    })}
  </div>
);

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [T_ANS, T_ANS + 0.25], [0, 1], clamp);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 1170, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.8)", borderRadius: 34, padding: "22px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 96, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>4本で止まった！</div>
      <div style={{ fontSize: 40, fontWeight: 700, marginTop: 6 }}>そっと吊るすなら 2本でOK</div>
    </div>
  );
};

const Slow: React.FC<{ t: number }> = ({ t }) => {
  const w = SLOW.find(([a, b]) => t >= a && t < b);
  if (!w) return null;
  const o = Math.min(interpolate(t, [w[0], w[0] + 0.15], [0, 1], clamp), interpolate(t, [w[1] - 0.2, w[1]], [1, 0], clamp));
  return (
    <div style={{ position: "absolute", right: 46, top: 760, opacity: o, fontFamily: FONT, fontSize: 44, fontWeight: 900, color: "#fff",
      background: "rgba(0,0,0,0.5)", border: "3px solid #fff", borderRadius: 14, padding: "4px 18px", textShadow: SHADOW }}>スロー</div>
  );
};

export const RubberShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 36%)" }} />
      <Header t={t} />
      <Chips t={t} />
      <Slow t={t} />
      <Answer t={t} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
