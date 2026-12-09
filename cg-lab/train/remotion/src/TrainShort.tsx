import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { DURATION, LINES, L, people, pull, motion, T_MOVE, START_KGF, RUN_KGF, PERSON, TRUCK_PEOPLE } from "./plan";
const NFR = Math.round(DURATION * 24);

const FONT = "'Noto Sans JP', sans-serif";
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd21f", GREEN = "#5ee36a", RED = "#ff5a4f", BLUE = "#4fb3ff";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
const sm = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const SHIRTS = ["#ff7a3d", "#3d8bff", "#ffcc33"];

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const i = LINES.findIndex((l, k) => t >= l.at - 0.05 && t < Math.min(l.end + 0.5, (LINES[k + 1]?.at ?? 1e9) - 0.08));
  if (i < 0) return null;
  const line = LINES[i];
  const endT = Math.min(line.end + 0.5, (LINES[i + 1]?.at ?? 1e9) - 0.08);
  const o = Math.min(interpolate(t - line.at, [-0.05, 0.12], [0, 1], clamp), interpolate(endT - t, [0, 0.12], [0, 1], clamp));
  const big = line.id === "n01" || line.id === "n07";
  return (
    <div style={{ position: "absolute", top: 230, left: 40, right: 40, textAlign: "center", fontFamily: FONT, fontWeight: 900,
      fontSize: big ? 84 : 58, lineHeight: 1.3, color: line.id === "n07" ? YELLOW : "#fff", whiteSpace: "pre-line", opacity: o, textShadow: SHADOW,
      transform: `translateY(${(1 - o) * 10}px)` }}>
      {line.text}
    </div>
  );
};

// 力のメーター: 引く力 と 必要な力
const Meter: React.FC<{ t: number; n: number }> = ({ t, n }) => {
  const o = interpolate(t, [L.n03.at, L.n03.at + 0.4], [0, 1], clamp);
  const moving = t >= T_MOVE;
  const need = moving ? lerp(START_KGF, RUN_KGF, sm((t - T_MOVE) / 0.6)) : START_KGF;
  const needO = interpolate(t, [L.n04.at, L.n04.at + 0.3], [0, 1], clamp);
  const f = pull(t);
  const MAXF = 120, W = 840;
  const x = (v: number) => (v / MAXF) * W;
  const ok = f >= need && needO > 0;
  const { v, x: dist } = motion(t);
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 230, opacity: o, fontFamily: FONT, color: "#fff",
      background: "rgba(8,10,14,0.82)", borderRadius: 28, padding: "20px 30px 26px", border: "2px solid rgba(255,255,255,0.18)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <div style={{ fontSize: 34, fontWeight: 900 }}>🧍 × {n}人</div>
        <div style={{ fontSize: 30, fontWeight: 700 }}>引く力 <span style={{ fontSize: 60, fontWeight: 900, color: ok ? YELLOW : GREEN, fontVariantNumeric: "tabular-nums" }}>{Math.round(f)}</span>kg分</div>
      </div>
      <div style={{ position: "relative", height: 46, marginTop: 12, background: "rgba(255,255,255,0.12)", borderRadius: 12 }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: x(f), background: ok ? YELLOW : GREEN, borderRadius: 12 }} />
        {Array.from({ length: n }, (_, i) => (
          <div key={i} style={{ position: "absolute", left: x(PERSON * (i + 1)) - 2, top: 0, bottom: 0, width: 4, background: "rgba(0,0,0,0.35)" }} />
        ))}
        <div style={{ position: "absolute", left: x(need) - 3, top: -10, bottom: -10, width: 6, background: RED, opacity: needO, borderRadius: 3 }} />
      </div>
      <div style={{ position: "relative", height: 44, opacity: needO }}>
        <div style={{ position: "absolute", left: Math.min(x(need) - 160, W - 340), width: 360, textAlign: "center", fontSize: 28, fontWeight: 900, color: RED, top: 8 }}>
          {moving && t > T_MOVE + 0.6 ? `走り続けるのに ${RUN_KGF}kg分` : `動き出すのに ${START_KGF}kg分`}
        </div>
      </div>
      <div style={{ marginTop: 8, fontSize: 30, fontWeight: 700, opacity: interpolate(t, [T_MOVE, T_MOVE + 0.5], [0, 1], clamp) }}>
        進んだ距離 <span style={{ fontSize: 48, fontWeight: 900, color: YELLOW, fontVariantNumeric: "tabular-nums" }}>{(dist * 100).toFixed(0)}</span>cm
        <span style={{ marginLeft: 30 }}>速さ <span style={{ fontSize: 48, fontWeight: 900, color: BLUE, fontVariantNumeric: "tabular-nums" }}>{(v * 3.6).toFixed(2)}</span>km/h</span>
      </div>
    </div>
  );
};

// 鉄の車輪とタイヤの比べ
const Compare: React.FC<{ t: number }> = ({ t }) => {
  const o = Math.min(interpolate(t, [L.n08.at, L.n08.at + 0.3], [0, 1], clamp), interpolate(t, [L.n10.at - 0.3, L.n10.at], [1, 0], clamp));
  if (o <= 0) return null;
  const tr = interpolate(t, [L.n09.at, L.n09.at + 0.3], [0, 1], clamp);
  const card = (title: string, img: React.ReactNode, n: number, col: string, op: number) => (
    <div style={{ flex: 1, textAlign: "center", opacity: op, background: "rgba(8,10,14,0.8)", borderRadius: 26, padding: "18px 10px", border: `3px solid ${col}` }}>
      <div style={{ fontSize: 34, fontWeight: 900 }}>{title}</div>
      <div style={{ height: 130, display: "flex", alignItems: "center", justifyContent: "center" }}>{img}</div>
      <div style={{ fontSize: 30, fontWeight: 700 }}>30トンを動かすのに</div>
      <div style={{ fontSize: 70, fontWeight: 900, color: col }}>{n}人</div>
    </div>
  );
  const wheel = (
    <svg width="220" height="120" viewBox="0 0 220 120">
      <rect x="0" y="92" width="220" height="16" fill="#9aa0a6" />
      <circle cx="110" cy="50" r="42" fill="#3b3d40" stroke="#777" strokeWidth="4" />
      <circle cx="110" cy="92" r="3" fill="#ffd21f" />
    </svg>
  );
  const tire = (
    <svg width="220" height="120" viewBox="0 0 220 120">
      <rect x="0" y="100" width="220" height="16" fill="#777" />
      <path d="M68 58 a42 42 0 1 1 84 0 L150 100 L70 100 Z" fill="#222" />
      <circle cx="110" cy="58" r="18" fill="#999" />
      <rect x="70" y="96" width="80" height="6" fill="#ff5a4f" />
    </svg>
  );
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: 520, display: "flex", gap: 26, opacity: o, fontFamily: FONT, color: "#fff" }}>
      {card("鉄の車輪とレール", wheel, 3, YELLOW, 1)}
      {card("タイヤと道路", tire, TRUCK_PEOPLE, RED, tr)}
    </div>
  );
};

export const TrainShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const n = people(t);

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img src={staticFile(`frames/f${String(Math.min(frame + 1, NFR)).padStart(4, "0")}.png`)} style={{ position: "absolute", width, height }} />
      <Telop t={t} />
      <Compare t={t} />
      <Meter t={t} n={n} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
