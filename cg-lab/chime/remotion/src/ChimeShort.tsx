import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import hits from "../../data/hits.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)";

type T = { text: string; from: number; to: number; y: number; small?: boolean };

const Telop: React.FC<{ t: number; tl: T }> = ({ t, tl }) => {
  const fadeIn = interpolate(t - tl.from, [0, 0.25], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(tl.to - t, [0, 0.35], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [12, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div
      style={{
        position: "absolute",
        top: `${tl.y * 100}%`,
        left: 60,
        right: 60,
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: tl.small ? 500 : 700,
        fontSize: tl.small ? 42 : 64,
        lineHeight: 1.38,
        letterSpacing: tl.small ? "0.12em" : "0.03em",
        color: "#fff",
        whiteSpace: "pre-line",
        opacity: o,
        transform: `translateY(${rise}px)`,
        textShadow: SHADOW,
      }}
    >
      {tl.text}
    </div>
  );
};

// 何枚目のバーを鳴らしたか（実時間のカットだけ）
const Counter: React.FC<{ t: number }> = ({ t }) => {
  const c = edit.counter;
  if (t < c.from - 0.3 || t > c.to + 0.5) return null;
  const n = (hits as { t: number }[]).filter((h) => h.t <= t).length;
  const last = (hits as { t: number }[]).filter((h) => h.t <= t).slice(-1)[0];
  const pop = last ? interpolate(t - last.t, [0, 0.12], [1.12, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  const o = Math.min(
    interpolate(t - c.from, [-0.3, 0.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(c.to - t, [-0.5, 0], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  return (
    <div
      style={{
        position: "absolute",
        bottom: "7.5%",
        width: "100%",
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 500,
        fontSize: 44,
        letterSpacing: "0.08em",
        color: "#fff",
        opacity: o * 0.92,
        textShadow: SHADOW,
        fontVariantNumeric: "tabular-nums",
      }}
    >
      ♪ <span style={{ display: "inline-block", transform: `scale(${pop})`, minWidth: "1.3em" }}>{n}</span> / 64
    </div>
  );
};

export const ChimeShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.9, edit.duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.22) 100%)" }} />
      {(edit.telops as T[]).filter((tl) => t >= tl.from && t < tl.to).map((tl, i) => (
        <Telop key={i} t={t} tl={tl} />
      ))}
      <Counter t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
