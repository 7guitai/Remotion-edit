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
const TD = tl.t_drop as number[];
const TC = tl.t_col as number[];
const DIA = [0.24, 0.066, 0.032, 0.04];
const APEX = (tl.apex as number[]).map((a, k) => a - DIA[k]);
const TAP = tl.t_apex as number[];
const TOP = tl.top_h as (number | null)[][];
const T_CEIL = tl.t_ceil as number;
const [SLOW_A, SLOW_B] = tl.slow as number[];
const T_ANS = SLOW_B + 1.0;
const CEIL = tl.ceil as number;

const stageAt = (t: number) => {
  let s = 0;
  for (let k = 0; k < 4; k++) if (t >= TD[k] - 0.6) s = k;
  return s;
};

// 段 s の、いまの時刻までの最高点
const maxSoFar = (s: number, f: number) => {
  let m = 0;
  for (let i = Math.max(0, Math.floor(TC[s] * tl.fps)); i <= Math.min(f, TOP.length - 1); i++) {
    const h = TOP[i][s];
    if (h !== null && h - DIA[s] > m) m = h - DIA[s];
  }
  return m;
};

const Header: React.FC<{ t: number; f: number }> = ({ t, f }) => {
  const s = stageAt(t);
  const started = t >= TC[s];
  const h = started ? maxSoFar(s, f) : 0;
  const hit = s === 3 && t >= T_CEIL;
  const pop = interpolate(t, [T_CEIL, T_CEIL + 0.12, T_CEIL + 0.4], [1, 1.35, 1], clamp);
  return (
    <div style={{ position: "absolute", top: 190, left: 30, right: 30, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ fontSize: 50, fontWeight: 700 }}>20cmの高さから落とすだけ。</div>
      <div style={{ fontSize: 64, fontWeight: 900, marginTop: 2 }}>何段重ねたら天井に届く？</div>
      <div style={{ display: "flex", justifyContent: "center", alignItems: "baseline", gap: 18, marginTop: 6 }}>
        <div style={{ fontSize: 54, fontWeight: 900, color: "#fff" }}>{s + 1}段</div>
        <div style={{ fontSize: 112, fontWeight: 900, color: hit ? RED : YELLOW, fontVariantNumeric: "tabular-nums",
          transform: `scale(${hit ? pop : 1})` }}>
          {hit ? "天井！" : `${h.toFixed(2)}m`}
        </div>
      </div>
    </div>
  );
};

const Chips: React.FC<{ t: number }> = ({ t }) => {
  const s = stageAt(t);
  return (
    <div style={{ position: "absolute", top: 1590, left: 30, right: 30, display: "flex", justifyContent: "center", gap: 14, fontFamily: FONT }}>
      {APEX.map((a, k) => {
        const done = k === 3 ? t >= T_CEIL : t >= TAP[k];
        const cur = k === s;
        const col = done ? (k === 3 ? RED : YELLOW) : "rgba(255,255,255,0.75)";
        return (
          <div key={k} style={{ width: 228, padding: "10px 0 8px", borderRadius: 20, textAlign: "center",
            background: cur ? "rgba(0,0,0,0.62)" : "rgba(0,0,0,0.42)", border: `3px solid ${cur ? "#fff" : "transparent"}`,
            transform: `scale(${cur ? 1.06 : 1})`, textShadow: SHADOW }}>
            <div style={{ fontSize: 38, fontWeight: 900, color: "#fff" }}>{k + 1}段</div>
            <div style={{ fontSize: 44, fontWeight: 900, height: 56, color: col }}>
              {done ? (k === 3 ? "天井！" : `${a.toFixed(2)}m`) : "？"}
            </div>
          </div>
        );
      })}
    </div>
  );
};

const Slow: React.FC<{ t: number }> = ({ t }) => {
  if (t < SLOW_A || t > SLOW_B) return null;
  const o = interpolate(t, [SLOW_A, SLOW_A + 0.15, SLOW_B - 0.2, SLOW_B], [0, 1, 1, 0], clamp);
  return (
    <div style={{ position: "absolute", top: 1440, left: 0, right: 0, textAlign: "center", fontFamily: FONT, fontSize: 40,
      fontWeight: 700, color: "#fff", opacity: o * 0.9, letterSpacing: 6, textShadow: SHADOW }}>スロー ×1/8</div>
  );
};

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [T_ANS, T_ANS + 0.25], [0, 1], clamp);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 1080, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, fontFamily: FONT,
      background: "rgba(10,10,12,0.8)", borderRadius: 34, padding: "24px 30px", textAlign: "center", color: "#fff", border: `3px solid ${GREEN}` }}>
      <div style={{ fontSize: 44, fontWeight: 700 }}>答え</div>
      <div style={{ fontSize: 100, fontWeight: 900, color: GREEN, lineHeight: 1.15 }}>4段で天井</div>
      <div style={{ fontSize: 36, fontWeight: 700, marginTop: 6 }}>下のボールの勢いが、軽いボールに次々渡される</div>
    </div>
  );
};

export const BallStackShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 34%)" }} />
      <Header t={t} f={frame} />
      <Chips t={t} />
      <Slow t={t} />
      <Answer t={t} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
