import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)";

type Line = { id: string; text: string; start: number; end: number; y: number };

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: n.y ?? 0.66, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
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
        position: "absolute", top: `${line.y * 100}%`, left: 60, right: 60, textAlign: "center",
        fontFamily: FONT, fontWeight: 700, fontSize: 64, lineHeight: 1.38, letterSpacing: "0.03em",
        color: "#fff", whiteSpace: "pre-line", opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW,
      }}
    >
      {line.text}
    </div>
  );
};

// 引き抜いた枚数（1枚目・2枚目）
const PullBadge: React.FC<{ t: number }> = ({ t }) => {
  const marks = [{ at: 24.3, n: 1 }, { at: 29.1, n: 2 }];
  const cur = marks.filter((m) => t >= m.at).slice(-1)[0];
  if (!cur || t > 34.0) return null;
  const pop = interpolate(t - cur.at, [0, 0.15, 0.3], [0.6, 1.12, 1], { extrapolateRight: "clamp" });
  const o = Math.min(interpolate(t - cur.at, [0, 0.12], [0, 1], { extrapolateRight: "clamp" }),
    interpolate(34.0 - t, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }));
  return (
    <div style={{ position: "absolute", top: "11%", width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 700,
      fontSize: 86, color: cur.n === 2 ? "#ffd21f" : "#fff", textShadow: SHADOW, opacity: o, transform: `scale(${pop})` }}>
      {cur.n}枚目
    </div>
  );
};

export const CardhouseShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.7, edit.duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.22) 100%)" }} />
      <PullBadge t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
