import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import sep from "../../data/sep.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)";
const YELLOW = "#ffd21f";

type Line = { id: string; text: string; start: number; end: number; y: number };

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: n.y ?? 0.7, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div
      style={{
        position: "absolute", top: `${line.y * 100}%`, left: 50, right: 50, textAlign: "center",
        fontFamily: FONT, fontWeight: 700, fontSize: 60, lineHeight: 1.38, letterSpacing: "0.02em",
        color: "#fff", whiteSpace: "pre-line", opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW,
      }}
    >
      {line.text}
    </div>
  );
};

// 先端のズレ（3本の先端どうしの距離の最大）と、放してからの時間
const fmt = (mm: number): [string, string] => {
  if (mm < 0.01) return [mm.toFixed(4), "mm"];
  if (mm < 1) return [mm.toFixed(3), "mm"];
  if (mm < 10) return [mm.toFixed(2), "mm"];
  if (mm < 100) return [mm.toFixed(1), "mm"];
  return [(mm / 10).toFixed(0), "cm"];
};
const LOG0 = -3, LOG1 = 3; // 0.001 mm 〜 1 m（対数目盛り）
const pos = (mm: number) => Math.min(1, Math.max(0, (Math.log10(Math.max(mm, 1e-6)) - LOG0) / (LOG1 - LOG0)));
const TICKS: [number, string][] = [[0.001, "0.001mm"], [0.08, "髪の毛の太さ"], [10, "1cm"], [1000, "1m"]];

const Meter: React.FC<{ frame: number; t: number }> = ({ frame, t }) => {
  const { from, to } = edit.meter;
  if (t < from - 0.3 || t > to + 0.5) return null;
  const o = Math.min(interpolate(t, [from - 0.3, from + 0.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(t, [to, to + 0.5], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const mm = (sep as number[])[Math.min(frame, sep.length - 1)];
  const [num, unit] = fmt(mm);
  const big = mm >= 5;
  const col = big ? YELLOW : "#fff";
  const since = t - edit.release;
  return (
    <div style={{ position: "absolute", top: 120, left: 70, right: 70, opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <div style={{ fontWeight: 700, fontSize: 40 }}>
          先端のズレ <span style={{ fontSize: 76, color: col, fontVariantNumeric: "tabular-nums" }}>{num}</span>
          <span style={{ fontSize: 44, color: col }}> {unit}</span>
        </div>
        <div style={{ fontWeight: 500, fontSize: 38, fontVariantNumeric: "tabular-nums" }}>
          {since < 0 ? "放す前" : `放してから ${since.toFixed(1)}秒`}
        </div>
      </div>
      <div style={{ position: "relative", marginTop: 12, height: 14, borderRadius: 7, background: "rgba(255,255,255,0.28)", boxShadow: "0 2px 10px rgba(0,0,0,0.35)" }}>
        <div style={{ width: `${pos(mm) * 100}%`, height: "100%", borderRadius: 7, background: col }} />
        {TICKS.map(([v, label], i) => (
          <div key={i} style={{ position: "absolute", left: `${pos(v) * 100}%`, top: -4, height: 22, width: 3, marginLeft: -1.5, background: "rgba(255,255,255,0.9)" }}>
            <div style={{ position: "absolute", top: 26, left: 0, transform: `translateX(${i === 0 ? "-10%" : i === TICKS.length - 1 ? "-90%" : "-50%"})`,
              whiteSpace: "nowrap", fontSize: 26, fontWeight: 500 }}>{label}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const PendulumShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.7, edit.duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 18%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.25) 100%)" }} />
      <Meter frame={frame} t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
