import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import ov from "../../data/overlay.json";

const FONT = "'Noto Sans JP', sans-serif";
const W = 1080;
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd21f";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const RAINBOW = "linear-gradient(90deg, #ff4b4b, #ffb02e, #ffe14a, #5ee36a, #36c9ff, #6f7bff, #c86bff)";

type Shot = { id: string; start: number; end: number; kind: string; speed?: number };
const SHOTS = edit.shots as Shot[];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.start && t < s.end) ?? SHOTS[SHOTS.length - 1];

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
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
    <div style={{ position: "absolute", top: "13%", left: 40, right: 40, textAlign: "center", fontFamily: FONT,
      fontWeight: 700, fontSize: 60, lineHeight: 1.38, letterSpacing: "0.02em", color: "#fff", whiteSpace: "pre-line",
      opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

const fmtSpread = (mm: number) => (mm < 1 ? `${mm.toFixed(3)} mm` : mm < 10 ? `${mm.toFixed(2)} mm` : mm < 100 ? `${mm.toFixed(1)} mm` : `${(mm / 10).toFixed(0)} cm`);

// 放してからの時間と、100本の先端の広がり
const Timer: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = shotAt(t);
  const inMain = t >= edit.timer.from && t < edit.timer.to;
  const inSlow = s.id === "F_slow";
  if (!inMain && !inSlow) return null;
  const o = inMain ? fade(t, edit.timer.from, edit.timer.to, 0.2) : fade(t, s.start, s.end, 0.2);
  const ts = Math.max(0, ov.ts[frame] ?? 0);
  const mm = ov.spread[frame] ?? 0;
  const split = mm >= 50;
  const held = (ov.ts[frame] ?? -1) < 0;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1420, display: "flex", justifyContent: "center", opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ padding: "12px 34px 16px", borderRadius: 26, background: "rgba(8,9,12,0.66)", border: `2px solid ${split ? YELLOW : "rgba(255,255,255,0.22)"}`, minWidth: 620, textAlign: "center" }}>
        <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.9 }}>
          {inSlow ? <span style={{ color: YELLOW }}>▶ スロー 1/4　</span> : null}{held ? "○ 放す前" : "● 放してから"}
        </div>
        <div style={{ fontSize: 96, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.05, color: split ? YELLOW : "#fff" }}>
          {ts.toFixed(2)}<span style={{ fontSize: 50, marginLeft: 8 }}>秒</span>
        </div>
        <div style={{ fontSize: 34, fontWeight: 700, marginTop: 4, fontVariantNumeric: "tabular-nums" }}>
          100本の先端の広がり <span style={{ color: split ? YELLOW : "#fff" }}>{fmtSpread(mm)}</span>
        </div>
      </div>
    </div>
  );
};

// 前回との比べ
const Compare: React.FC<{ t: number }> = ({ t }) => {
  const { from, to } = edit.compare;
  if (t < from || t > to) return null;
  const o = fade(t, from, to, 0.3);
  const g1 = interpolate(t, [from, from + 0.5], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const g2 = interpolate(t, [39.0, 39.5], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const g3 = interpolate(t, [44.0, 44.6], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
  const row = (label: string, sub: string, sec: string, g: number, hi: boolean) => (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 20, opacity: g, transform: `translateX(${(1 - g) * 30}px)`,
      padding: "14px 22px", borderRadius: 18, background: hi ? "rgba(255,255,255,0.08)" : "transparent", marginTop: 10 }}>
      <div style={{ textAlign: "left" }}>
        <div style={{ fontSize: 40, fontWeight: 900 }}>{label}</div>
        <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.85 }}>{sub}</div>
      </div>
      <div style={{ fontSize: 72, fontWeight: 900, fontVariantNumeric: "tabular-nums", color: hi ? YELLOW : "#fff" }}>{sec}<span style={{ fontSize: 38, marginLeft: 6 }}>秒</span></div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 48, right: 48, top: 1250, opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ padding: "18px 18px 20px", borderRadius: 28, background: "rgba(8,9,12,0.78)", border: "3px solid transparent",
        backgroundImage: `linear-gradient(rgba(8,9,12,0.86), rgba(8,9,12,0.86)), ${RAINBOW}`, backgroundOrigin: "border-box", backgroundClip: "padding-box, border-box" }}>
        <div style={{ fontSize: 32, fontWeight: 700, textAlign: "center", opacity: 0.9 }}>となりどうしの先端が 5cm ズレるまで</div>
        {row("前回", "3本・0.001度ずつ", "10.8", g1, false)}
        {row("今回", "100本・0.0001度ずつ（10分の1）", "11.5", g2, true)}
        <div style={{ textAlign: "center", marginTop: 8, opacity: g3, transform: `scale(${0.8 + 0.2 * g3})` }}>
          <span style={{ fontSize: 46, fontWeight: 900, color: YELLOW }}>差は10分の1なのに、たった +0.7秒</span>
        </div>
      </div>
    </div>
  );
};

export const Chaos100Short: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], clamp);
  void W;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.3) 100%)" }} />
      <Timer t={t} frame={frame} />
      <Compare t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
