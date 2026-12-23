import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import script from "../../script.json";
import tl from "../../data/timeline.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)";
const YELLOW = "#ffd21f", RED = "#ff5a4f";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const L = tl.lines as unknown as Record<string, [number, number]>;
const IDS = script.lines.map((l) => l.id);
const LAND = tl.land as number[];
const T_CRACK = tl.t_crack;

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const k = IDS.findIndex((id, i) => {
    const [a, b] = L[id];
    const next = IDS[i + 1] ? L[IDS[i + 1]][0] : 1e9;
    return t >= a - 0.05 && t < Math.min(b + 0.45, next - 0.08);
  });
  if (k < 0) return null;
  const id = IDS[k];
  const [a, b] = L[id];
  const end = Math.min(b + 0.45, IDS[k + 1] ? L[IDS[k + 1]][0] - 0.08 : 1e9);
  const o = Math.min(interpolate(t - a, [-0.05, 0.12], [0, 1], clamp), interpolate(end - t, [0, 0.12], [0, 1], clamp));
  const text = script.lines[k].text;
  const big = id === "n01";
  return (
    <div style={{ position: "absolute", top: big ? 300 : 250, left: 44, right: 44, textAlign: "center", fontFamily: FONT,
      fontWeight: big ? 900 : 700, fontSize: big ? 78 : 54, lineHeight: 1.38, color: "#fff", whiteSpace: "pre-line",
      opacity: o, transform: `translateY(${(1 - o) * 10}px)`, textShadow: SHADOW }}>
      {text}
    </div>
  );
};

// 何冊・何kg・卵1個あたり
const Counter: React.FC<{ t: number }> = ({ t }) => {
  const o = Math.min(interpolate(t, [L.n03[0], L.n03[0] + 0.4], [0, 1], clamp), interpolate(t, [L.n09[0] - 0.3, L.n09[0]], [1, 0], clamp));
  if (o <= 0) return null;
  const n = LAND.filter((a) => t >= a).length;
  const kg = n * tl.book_kg;
  const broke = t >= T_CRACK;
  const pop = LAND.reduce((m, a) => (t >= a && t < a + 0.25 ? 1 - (t - a) / 0.25 : m), 0);
  const col = broke ? RED : n >= 15 ? YELLOW : "#fff";
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 260, opacity: o, fontFamily: FONT, color: "#fff",
      background: "rgba(10,10,12,0.72)", borderRadius: 30, padding: "20px 34px 24px", border: `2px solid ${broke ? RED : "rgba(255,255,255,0.2)"}` }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>📚 本 <span style={{ fontSize: 96, fontWeight: 900, color: col, display: "inline-block",
          transform: `scale(${1 + 0.15 * pop})`, fontVariantNumeric: "tabular-nums" }}>{n}</span>冊</div>
        <div style={{ fontSize: 34, fontWeight: 700, textAlign: "right" }}>
          <span style={{ fontSize: 64, fontWeight: 900, color: col, fontVariantNumeric: "tabular-nums" }}>{kg.toFixed(1)}</span>kg
        </div>
      </div>
      <div style={{ marginTop: 6, fontSize: 32, fontWeight: 700, opacity: 0.92 }}>
        🥚 卵1個あたり <span style={{ fontSize: 44, fontWeight: 900, color: col, fontVariantNumeric: "tabular-nums" }}>{(kg / 4).toFixed(1)}</span>kg
        {broke ? <span style={{ marginLeft: 24, fontSize: 44, fontWeight: 900, color: RED }}>割れた！</span> : null}
      </div>
    </div>
  );
};

// アーチの図（上からの力が殻全体に分かれる）と、横からの一点
const Diagram: React.FC<{ t: number }> = ({ t }) => {
  const a = L.n09[0], m = L.n10[0], e = L.n10[1] + 0.4;
  const o = Math.min(interpolate(t, [a, a + 0.3], [0, 1], clamp), interpolate(t, [e - 0.3, e], [1, 0], clamp));
  if (o <= 0) return null;
  const side = t >= m;
  const g = interpolate(t, [side ? m : a + 0.6, (side ? m : a + 0.6) + 1.2], [0, 1], clamp);
  const arrows = Array.from({ length: 9 }, (_, i) => {
    const th = Math.PI * (0.08 + 0.84 * (i / 8));
    const x = 270 + Math.cos(th) * 150, y = 300 - Math.sin(th) * 200;
    const dx = Math.cos(th) * 40 * g, dy = -Math.sin(th) * 40 * g;
    return <line key={i} x1={x} y1={y} x2={x + dx} y2={y + dy} stroke={YELLOW} strokeWidth={7} strokeLinecap="round" opacity={g} />;
  });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 560, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "rgba(10,10,12,0.72)", borderRadius: 34, padding: "20px 30px 26px" }}>
        <svg width={540} height={420} viewBox="0 0 540 420">
          <path d="M120 300 C120 40, 420 40, 420 300 C420 420, 120 420, 120 300 Z" fill="#c98f62" stroke="#fff" strokeWidth={5} />
          {!side ? (
            <>
              <line x1={270} y1={-10} x2={270} y2={78} stroke={RED} strokeWidth={14} strokeLinecap="round" />
              <polygon points="250,70 290,70 270,100" fill={RED} />
              {arrows}
            </>
          ) : (
            <>
              <line x1={-10} y1={250} x2={95} y2={250} stroke={RED} strokeWidth={14} strokeLinecap="round" />
              <polygon points="88,230 88,270 120,250" fill={RED} />
              <path d={`M122 250 l${18 * g} ${-24 * g} l${10 * g} ${30 * g} l${16 * g} ${-20 * g} l${12 * g} ${26 * g}`} stroke="#222" strokeWidth={5} fill="none" opacity={g} />
            </>
          )}
        </svg>
        <div style={{ textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 40, color: side ? RED : YELLOW, marginTop: 4 }}>
          {side ? "横からの一点 → 割れやすい" : "上から → 殻全体で受け止める"}
        </div>
      </div>
    </div>
  );
};

export const EggsShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const flash = t >= T_CRACK ? Math.max(0, 1 - (t - T_CRACK) / 0.18) * 0.35 : 0;
  const endFade = interpolate(frame, [durationInFrames - 16, durationInFrames - 1], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.32) 0%, rgba(0,0,0,0) 26%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.3) 100%)" }} />
      <AbsoluteFill style={{ backgroundColor: "white", opacity: flash }} />
      <Telop t={t} />
      <Diagram t={t} />
      <Counter t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
