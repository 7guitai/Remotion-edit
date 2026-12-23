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
type St = { n: number; t0: number; t_contact: number; t_tear: number | null; t_bottom: number | null };
const ST = tl.stages as St[];
const T_ANS = tl.t_ans as number;

const stageAt = (t: number) => ST.reduce((k, s, i) => (t >= s.t0 ? i : k), 0);

const Header: React.FC<{ t: number }> = ({ t }) => {
  const i = stageAt(t);
  const s = ST[i];
  const pop = interpolate(t, [s.t0, s.t0 + 0.08, s.t0 + 0.22], [1.35, 1.08, 1], clamp);
  const broke = s.t_tear !== null && t >= s.t_tear;
  const bo = s.t_tear !== null ? interpolate(t, [s.t_tear, s.t_tear + 0.12], [0, 1], clamp) : 0;
  const col = broke ? RED : i === ST.length - 1 && t >= T_ANS ? GREEN : YELLOW;
  return (
    <div style={{ position: "absolute", top: 190, left: 30, right: 30, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 54, fontWeight: 700 }}>ティッシュ何枚で</div>
      <div style={{ fontSize: 66, fontWeight: 900, marginTop: 0 }}>鉄球を受け止められる？</div>
      <div style={{ position: "relative", height: 170, marginTop: 4 }}>
        <div style={{ fontSize: 150, fontWeight: 900, color: col, lineHeight: 1.1, transform: `scale(${pop})`, fontVariantNumeric: "tabular-nums" }}>
          {s.n}<span style={{ fontSize: 90 }}>枚</span>
        </div>
        {broke && (
          <div style={{ position: "absolute", left: 0, right: 0, top: 150, fontSize: 64, fontWeight: 900, color: RED, opacity: bo,
            transform: `scale(${1.4 - 0.4 * bo}) rotate(-4deg)` }}>ビリッ！ 破れた</div>
        )}
      </div>
    </div>
  );
};

const Chips: React.FC<{ t: number }> = ({ t }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: 1560, display: "flex", justifyContent: "center", gap: 12, fontFamily: FONT }}>
    {ST.map((s, i) => {
      if (t < s.t0) return <div key={i} style={{ width: 176 }} />;
      const broke = s.t_tear !== null && t >= s.t_tear;
      const ok = s.t_tear === null && t >= T_ANS;
      const c = broke ? RED : ok ? GREEN : "#fff";
      const p = interpolate(t, [s.t0, s.t0 + 0.2], [0, 1], clamp);
      return (
        <div key={i} style={{ width: 176, padding: "8px 0 6px", borderRadius: 18, textAlign: "center", opacity: p,
          background: broke ? "rgba(60,0,0,0.55)" : ok ? "rgba(0,50,10,0.55)" : "rgba(0,0,0,0.42)", border: `3px solid ${broke ? RED : ok ? GREEN : "rgba(255,255,255,0.5)"}` }}>
          <div style={{ fontSize: 40, fontWeight: 900, color: c, textShadow: SHADOW }}>{s.n}枚</div>
          <div style={{ fontSize: 40, fontWeight: 900, color: c, height: 52 }}>{broke ? "×" : ok ? "○" : "…"}</div>
        </div>
      );
    })}
  </div>
);

const SLOW = (tl as any).slow as [number, number][];
const Slow: React.FC<{ t: number }> = ({ t }) => {
  const on = SLOW.some(([a, b]) => t >= a && t <= b);
  if (!on) return null;
  return (
    <div style={{ position: "absolute", right: 40, top: 640, fontFamily: FONT, fontSize: 40, fontWeight: 900, color: "#fff",
      background: "rgba(0,0,0,0.5)", borderRadius: 14, padding: "4px 16px", letterSpacing: 4 }}>スロー</div>
  );
};

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [T_ANS, T_ANS + 0.25], [0, 1], clamp);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 1010, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.8)", borderRadius: 34, padding: "22px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 88, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>16枚で受け止めた！</div>
      <div style={{ fontSize: 40, fontWeight: 700, marginTop: 6 }}>直径4cm・263gの鉄球を 32cmの高さから</div>
    </div>
  );
};

export const TissueShort: React.FC = () => {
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
