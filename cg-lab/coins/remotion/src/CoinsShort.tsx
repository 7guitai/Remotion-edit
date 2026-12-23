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
const COIN1 = tl.coin1 as number[];
const COIN2 = tl.coin2 as number[];
const T_SLIDE = tl.t_slide, T_RESET = tl.t_reset, T_ROLL = tl.t_roll;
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

// 何枚・何g
const Counter: React.FC<{ t: number }> = ({ t }) => {
  const o = Math.min(interpolate(t, [L.n03[0], L.n03[0] + 0.4], [0, 1], clamp), interpolate(t, [L.n11[0] - 0.3, L.n11[0]], [1, 0], clamp));
  if (o <= 0) return null;
  const part2 = t >= T_RESET;
  const list = part2 ? COIN2 : COIN1;
  const n = list.filter((a) => t >= a).length;
  const g = n * tl.coin_g;
  const moved = t >= (part2 ? T_ROLL : T_SLIDE);
  const pop = list.reduce((m, a) => (t >= a && t < a + 0.2 ? 1 - (t - a) / 0.2 : m), 0);
  const col = moved ? GREEN : !part2 && n >= 50 ? YELLOW : "#fff";
  const fade2 = part2 ? interpolate(t, [T_RESET, T_RESET + 0.3], [0, 1], clamp) : 1;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 260, opacity: o * fade2, fontFamily: FONT, color: "#fff",
      background: "rgba(10,10,12,0.72)", borderRadius: 30, padding: "18px 34px 22px", border: `2px solid ${moved ? GREEN : "rgba(255,255,255,0.2)"}` }}>
      <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.9 }}>{part2 ? "🛞 車輪つきの台にのせた本" : "📕 机に置いただけの本"}（0.9kg）</div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>10円玉 <span style={{ fontSize: 96, fontWeight: 900, color: col, display: "inline-block",
          transform: `scale(${1 + 0.15 * pop})`, fontVariantNumeric: "tabular-nums" }}>{n}</span>枚</div>
        <div style={{ fontSize: 34, fontWeight: 700, textAlign: "right" }}>
          <span style={{ fontSize: 64, fontWeight: 900, color: col, fontVariantNumeric: "tabular-nums" }}>{Math.round(g)}</span>g
          {moved ? <div style={{ fontSize: 44, fontWeight: 900, color: GREEN }}>動いた！</div> : null}
        </div>
      </div>
    </div>
  );
};

// 70枚 と 4枚 のくらべ（n10 のあいだ）
const Compare: React.FC<{ t: number }> = ({ t }) => {
  const a = L.n10[0], e = L.n10[1] + 0.4;
  const o = Math.min(interpolate(t, [a, a + 0.3], [0, 1], clamp), interpolate(t, [e - 0.3, e], [1, 0], clamp));
  if (o <= 0) return null;
  const Row: React.FC<{ label: string; n: number; c: string }> = ({ label, n, c }) => (
    <div style={{ display: "flex", alignItems: "center", gap: 18, marginTop: 10 }}>
      <div style={{ width: 200, fontSize: 36, fontWeight: 700 }}>{label}</div>
      <div style={{ height: 44, width: (n / 70) * 520 * interpolate(t, [a, a + 0.8], [0, 1], clamp) + 8, background: c, borderRadius: 10 }} />
      <div style={{ fontSize: 48, fontWeight: 900, color: c }}>{n}枚</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: 600, opacity: o, fontFamily: FONT, color: "#fff",
      background: "rgba(10,10,12,0.72)", borderRadius: 30, padding: "18px 30px 26px" }}>
      <Row label="そのまま" n={70} c={YELLOW} />
      <Row label="車輪つき" n={4} c={GREEN} />
    </div>
  );
};

// すべる（でこぼこがひっかかる）と 転がる（ほとんどこすれない）
const Diagram: React.FC<{ t: number }> = ({ t }) => {
  const a = L.n11[0], e = L.n11[1] + 0.4;
  const o = Math.min(interpolate(t, [a, a + 0.3], [0, 1], clamp), interpolate(t, [e - 0.3, e], [1, 0], clamp));
  if (o <= 0) return null;
  const second = t >= a + (L.n11[1] - a) * 0.55;
  const mv = ((t - a) * 40) % 40;
  const teeth = (y: number, up: boolean, dx: number) => {
    let d = `M${-40 + dx} ${y}`;
    for (let x = -40; x < 520; x += 20) d += ` L${x + 10 + dx} ${up ? y - 14 : y + 14} L${x + 20 + dx} ${y}`;
    return d;
  };
  const wob = Math.sin((t - a) * 30) * 2;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 650, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "rgba(10,10,12,0.72)", borderRadius: 34, padding: "20px 30px 26px", fontFamily: FONT }}>
        <svg width={520} height={300} viewBox="0 0 520 300">
          <defs><clipPath id="c"><rect x={0} y={0} width={520} height={300} /></clipPath></defs>
          <g clipPath="url(#c)">
            {!second ? (
              <>
                <rect x={120} y={70} width={260} height={90} fill="#2e5d8a" stroke="#fff" strokeWidth={4} transform={`translate(${wob} 0)`} />
                <path d={teeth(172, false, wob) + " L520 172 L520 160 L-40 160 Z"} fill="#2e5d8a" stroke="#fff" strokeWidth={3} />
                <path d={teeth(186, true, -mv * 0) + " L520 300 L-40 300 Z"} fill="#8a5a33" stroke="#fff" strokeWidth={3} />
                <text x={260} y={258} textAnchor="middle" fill={RED} fontSize={34} fontWeight={900}>ひっかかる！</text>
              </>
            ) : (
              <>
                <rect x={0} y={200} width={520} height={100} fill="#8a5a33" />
                <line x1={0} y1={200} x2={520} y2={200} stroke="#fff" strokeWidth={3} />
                <g transform={`translate(260 125) rotate(${(t - a) * 160})`}>
                  <circle r={75} fill="#c8502a" stroke="#fff" strokeWidth={4} />
                  <line x1={-75} y1={0} x2={75} y2={0} stroke="#fff" strokeWidth={3} />
                  <circle r={12} fill="#ddd" />
                </g>
                <circle cx={260} cy={200} r={10} fill={GREEN} />
              </>
            )}
          </g>
        </svg>
        <div style={{ textAlign: "center", fontWeight: 900, fontSize: 40, color: second ? GREEN : YELLOW, marginTop: 4 }}>
          {second ? "転がる → ほとんどこすれない" : "すべる → でこぼこがこすれ合う"}
        </div>
      </div>
    </div>
  );
};

export const CoinsShort: React.FC = () => {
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
      <Compare t={t} />
      <Counter t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
