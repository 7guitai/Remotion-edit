import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import ann from "../../data/annotations.json";

const FONT = "'Noto Sans JP', sans-serif";
const W = 1080, H = 1920;
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd21f";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Shot = { id: string; start: number; end: number; kind: string; release?: number; speed?: number; sim?: number };
const SHOTS = edit.shots as Shot[];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.start && t < s.end) ?? SHOTS[SHOTS.length - 1];
const simTime = (t: number) => {
  const s = shotAt(t);
  if (s.kind === "static") return -1;
  if (s.kind === "freeze") return s.sim!;
  if (s.kind === "drop") return t - s.release!;
  return (t - s.release!) * s.speed!;
};

type Line = { id: string; text: string; start: number; end: number; y: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: n.y ?? 0.13, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.2) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: `${line.y * 100}%`, left: 40, right: 40, textAlign: "center", fontFamily: FONT,
      fontWeight: 700, fontSize: 60, lineHeight: 1.38, letterSpacing: "0.02em", color: "#fff", whiteSpace: "pre-line",
      opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

// ストップウォッチ（手を離してからの時間）
const Stopwatch: React.FC<{ t: number }> = ({ t }) => {
  const sw = (edit.stopwatch as { from: number; to: number; slow?: string }[]).find((s) => t >= s.from && t < s.to);
  if (!sw) return null;
  const o = fade(t, sw.from, sw.to, 0.15);
  const ts = Math.max(0, simTime(t));
  const frozen = shotAt(t).kind === "freeze";
  const moving = ts > 0 && !frozen;
  return (
    <div style={{ position: "absolute", right: 44, top: frozen ? 1430 : 560, textAlign: "right", opacity: o, fontFamily: FONT, textShadow: SHADOW, color: "#fff" }}>
      <div style={{ display: "inline-block", padding: "10px 28px 12px", borderRadius: 24, background: "rgba(10,12,16,0.62)", border: "2px solid rgba(255,255,255,0.22)" }}>
        <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.9 }}>
          {frozen ? "一時停止" : sw.slow ? `スロー ${sw.slow}` : "実際の速さ"}
        </div>
        <div style={{ fontSize: 26, fontWeight: 700, color: moving || frozen ? YELLOW : "#bbb" }}>{ts > 0 ? "● 手を離してから" : "○ 手を離す前"}</div>
        <div style={{ fontSize: 80, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.05, color: frozen ? YELLOW : "#fff" }}>
          {ts.toFixed(3)}<span style={{ fontSize: 46, marginLeft: 8 }}>秒</span>
        </div>
      </div>
    </div>
  );
};

const pt = (key: string, frame: number) => {
  const a = (ann as Record<string, number[][]>)[key];
  const p = a[Math.min(frame, a.length - 1)];
  return [p[0] * W, p[1] * H];
};

// 点を指すラベル
const Label: React.FC<{ t: number; frame: number }> = ({ t, frame }) => (
  <>
    {(edit.labels as { from: number; to: number; pt: string; text: string; side: string }[]).map((l, i) => {
      if (t < l.from || t > l.to) return null;
      const o = fade(t, l.from, l.to, 0.2);
      const gap = 70;
      const wEst = l.text.length * 42 + 48;
      const hasR = (ann as Record<string, unknown>)[l.pt + "R"] !== undefined;
      let left = l.side === "left";
      let [x, y] = pt(l.pt, frame);
      if (left && x - gap - wEst < 12) {
        left = false;
        if (hasR) [x, y] = pt(l.pt + "R", frame);
      } else if (!left && x + gap + wEst > W - 12) left = true;
      const isFront = l.pt === "front";
      const col = isFront ? YELLOW : "#fff";
      return (
        <div key={i} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }}>
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            <line x1={left ? x - gap : x + gap} y1={y} x2={left ? x - 10 : x + 10} y2={y} stroke={col} strokeWidth={5} strokeLinecap="round" />
            <polygon points={left ? `${x - 4},${y} ${x - 22},${y - 11} ${x - 22},${y + 11}` : `${x + 4},${y} ${x + 22},${y - 11} ${x + 22},${y + 11}`} fill={col} />
          </svg>
          <div style={{ position: "absolute", top: y - 34, ...(left ? { right: W - (x - gap) + 8 } : { left: x + gap + 8 }), whiteSpace: "nowrap",
            padding: "6px 20px 8px", borderRadius: 16, background: isFront ? "rgba(255,210,31,0.95)" : "rgba(10,12,16,0.72)",
            color: isFront ? "#111" : "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 40, boxShadow: "0 4px 16px rgba(0,0,0,0.35)" }}>
            {l.text}
          </div>
        </div>
      );
    })}
  </>
);

// つり合い: 下の端にかかる2つの力
const Forces: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const { from, to } = edit.forces;
  if (t < from || t > to) return null;
  const [x0, y] = pt("bottom", frame);
  const x = x0 + 52;
  const grow = (a: number) => interpolate(t, [a, a + 0.6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const o = fade(t, from, to, 0.25);
  const L = 190;
  const g1 = grow(from + 0.9), g2 = grow(from + 2.4);
  const arrow = (dir: number, g: number, col: string) => {
    const y2 = y + dir * L * g;
    return g <= 0 ? null : (
      <g>
        <line x1={x} y1={y} x2={x} y2={y2 - dir * 18} stroke={col} strokeWidth={12} strokeLinecap="round" />
        <polygon points={`${x},${y2 + dir * 8} ${x - 22},${y2 - dir * 26} ${x + 22},${y2 - dir * 26}`} fill={col} />
      </g>
    );
  };
  const lab = (text: string, yy: number, col: string, g: number) => (
    <div style={{ position: "absolute", left: x + 36, top: yy - 30, opacity: g, color: col, fontFamily: FONT, fontWeight: 900,
      fontSize: 44, textShadow: SHADOW, whiteSpace: "nowrap" }}>{text}</div>
  );
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}>
        {arrow(-1, g2, "#4fb3ff")}
        {arrow(1, g1, "#ff5a4f")}
        <circle cx={x} cy={y} r={11} fill="#fff" />
      </svg>
      {lab("ばねが引っぱる力", y - L * 0.6, "#8fd0ff", g2)}
      {lab("重さ", y + L * 0.6, "#ff8f87", g1)}
    </div>
  );
};

export const SlinkyShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.3) 100%)" }} />
      <Forces t={t} frame={frame} />
      <Label t={t} frame={frame} />
      <Stopwatch t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
