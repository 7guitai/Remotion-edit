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
const T_SPIN = tl.t_spin, T_STOP = tl.t_stop, T_GO = tl.t_go;
const GREEN = "#5fe07a";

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

// ゆで卵（全部いっしょに回る）と生卵（殻だけ回って、中身は遅れる）の断面
const Diagram: React.FC<{ t: number }> = ({ t }) => {
  const a = L.n07[0], e = L.n08[1] + 0.4;
  const o = Math.min(interpolate(t, [a, a + 0.3], [0, 1], clamp), interpolate(t, [e - 0.3, e], [1, 0], clamp));
  if (o <= 0) return null;
  const brake = t >= L.n08[0];
  const shell = (t - a) * 220;
  const inner = brake ? shell * 0.35 : shell * 0.08;
  const Egg: React.FC<{ x: number; title: string; innerRot: number; col: string; liquid: boolean }> = ({ x, title, innerRot, col, liquid }) => (
    <g transform={`translate(${x} 170)`}>
      <ellipse rx={95} ry={125} fill="#e9dcc6" stroke="#fff" strokeWidth={5} transform={`rotate(${shell})`} />
      <line x1={0} y1={-125} x2={0} y2={-95} stroke="#222" strokeWidth={6} transform={`rotate(${shell})`} />
      <g transform={`rotate(${innerRot})`}>
        <ellipse rx={78} ry={106} fill={liquid ? "rgba(255,240,200,0.9)" : "#f6f1e6"} />
        <circle r={38} fill="#f2a31b" />
        <line x1={0} y1={-38} x2={0} y2={-100} stroke={liquid ? "#c07a00" : "#999"} strokeWidth={5} strokeDasharray="10 8" />
      </g>
      <path d="M -120 -150 A 150 150 0 0 1 120 -150" stroke={GREEN} strokeWidth={8} fill="none" markerEnd="url(#ah)" />
      <text y={330} textAnchor="middle" fill={col} fontSize={40} fontWeight={900}>{title}</text>
    </g>
  );
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 640, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "rgba(10,10,12,0.72)", borderRadius: 34, padding: "26px 24px 22px", fontFamily: FONT }}>
        <svg width={760} height={530} viewBox="-10 -20 760 530">
          <defs><marker id="ah" markerWidth={6} markerHeight={6} refX={3} refY={3} orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill={GREEN} /></marker></defs>
          <Egg x={180} title="ゆで卵" innerRot={shell} col="#fff" liquid={false} />
          <Egg x={560} title="生卵" innerRot={inner} col={RED} liquid />
          <text x={180} y={400} textAnchor="middle" fill="#ddd" fontSize={30} fontWeight={700}>中身もいっしょに回る</text>
          <text x={560} y={400} textAnchor="middle" fill="#ddd" fontSize={30} fontWeight={700}>{brake ? "中身がブレーキに" : "中身はなかなか回らない"}</text>
        </svg>
      </div>
    </div>
  );
};

// 「長く回ったのは？」の結果
const Result: React.FC<{ t: number }> = ({ t }) => {
  const a = L.n05[0], e = L.n06[1] + 0.5;
  const o = Math.min(interpolate(t, [a, a + 0.3], [0, 1], clamp), interpolate(t, [e - 0.3, e], [1, 0], clamp));
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 280, opacity: o, fontFamily: FONT, color: "#fff",
      background: "rgba(10,10,12,0.72)", borderRadius: 30, padding: "20px 34px", display: "flex", justifyContent: "space-around", fontSize: 44, fontWeight: 900 }}>
      <div>ゆで卵 <span style={{ color: GREEN }}>回り続ける</span></div>
      <div>生卵 <span style={{ color: RED }}>止まった</span></div>
    </div>
  );
};

export const EggSpinShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const flash = 0;
  const endFade = interpolate(frame, [durationInFrames - 16, durationInFrames - 1], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.32) 0%, rgba(0,0,0,0) 26%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.3) 100%)" }} />
      <AbsoluteFill style={{ backgroundColor: "white", opacity: flash }} />
      <Telop t={t} />
      <Diagram t={t} />
      <Result t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
