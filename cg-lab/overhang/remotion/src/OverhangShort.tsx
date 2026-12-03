import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import annotations from "../../data/annotations.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)";

type Line = { id: string; text: string; start: number; end: number; y: number };

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: (n as { y?: number }).y ?? 0.6, start: n.at - 0.05, end: Math.min(n.at + dur + 0.35, next - 0.08) };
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
        position: "absolute",
        top: `${line.y * 100}%`,
        left: 60,
        right: 60,
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: 64,
        lineHeight: 1.38,
        letterSpacing: "0.03em",
        color: "#fff",
        whiteSpace: "pre-line",
        opacity: o,
        transform: `translateY(${rise}px)`,
        textShadow: SHADOW,
      }}
    >
      {line.text}
    </div>
  );
};

type Row = { f: number; a: number[]; b: number[] };
type Overlay = { type: "dim" | "vline"; from: number; to: number; label?: string; side?: number; anchor?: string; rows: Row[] };

// 「1/2」のような分数は縦組みの分数で描く
const Label: React.FC<{ text: string }> = ({ text }) => {
  const m = text.match(/^(\d+)\/(\d+)$/);
  const common: React.CSSProperties = { fontFamily: FONT, fontWeight: 700, color: "#fff", textShadow: SHADOW, whiteSpace: "nowrap" };
  if (!m) return <div style={{ ...common, fontSize: 52 }}>{text}</div>;
  return (
    <div style={{ ...common, display: "inline-flex", flexDirection: "column", alignItems: "center", fontSize: 54, lineHeight: 1.05 }}>
      <span>{m[1]}</span>
      <span style={{ width: "1.3em", height: 4, background: "#fff", borderRadius: 2, margin: "3px 0", boxShadow: "0 1px 4px rgba(0,0,0,0.5)" }} />
      <span>{m[2]}</span>
    </div>
  );
};

const OverlayView: React.FC<{ ov: Overlay; frame: number }> = ({ ov, frame }) => {
  const { width, height, fps } = useVideoConfig();
  const f = frame + 1;
  const r = ov.rows.find((x) => x.f === f);
  if (!r) return null;
  const f0 = Math.round(ov.from * fps) + 1;
  const f1 = Math.round(ov.to * fps);
  const draw = interpolate(f - f0, [0, 9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const fade = Math.min(
    interpolate(f - f0, [0, 3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(f1 - f, [0, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
  );
  const A = { x: r.a[0] * width, y: r.a[1] * height };
  const B = { x: r.b[0] * width, y: r.b[1] * height };
  const P = { x: A.x + (B.x - A.x) * draw, y: A.y + (B.y - A.y) * draw };
  const dx = B.x - A.x, dy = B.y - A.y;
  const len = Math.hypot(dx, dy) || 1;
  const tx = -dy / len, ty = dx / len;
  const svg = { position: "absolute" as const, filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.55))" };
  if (ov.type === "vline") {
    return (
      <AbsoluteFill style={{ opacity: fade * 0.95 }}>
        <svg width={width} height={height} style={svg}>
          <line x1={A.x} y1={A.y} x2={P.x} y2={P.y} stroke="white" strokeWidth={3} strokeDasharray="12 9" strokeLinecap="round" />
        </svg>
      </AbsoluteFill>
    );
  }
  const tick = 14;
  const labelO = interpolate(f - f0, [6, 13], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * fade;
  const side = ov.side ?? -1;
  let labelStyle: React.CSSProperties;
  if (ov.anchor === "right") {
    labelStyle = { left: B.x + 22, top: B.y, transform: "translate(0, -50%)" };
  } else {
    // 線の中点から、法線方向に離す（side=-1 で上）
    const cx = (A.x + B.x) / 2, cy = (A.y + B.y) / 2;
    const s = Math.sign(ty) === 0 ? 1 : Math.sign(ty);
    const k = side * s * 18;
    labelStyle = { left: cx + tx * k, top: cy + ty * k, transform: `translate(-50%, ${side < 0 ? "-100%" : "0"})` };
  }
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={width} height={height} style={svg}>
        <line x1={A.x} y1={A.y} x2={P.x} y2={P.y} stroke="white" strokeWidth={3.5} strokeLinecap="round" />
        <line x1={A.x - tx * tick} y1={A.y - ty * tick} x2={A.x + tx * tick} y2={A.y + ty * tick} stroke="white" strokeWidth={3.5} strokeLinecap="round" />
        {draw > 0.98 && (
          <line x1={B.x - tx * tick} y1={B.y - ty * tick} x2={B.x + tx * tick} y2={B.y + ty * tick} stroke="white" strokeWidth={3.5} strokeLinecap="round" />
        )}
      </svg>
      <div style={{ position: "absolute", opacity: labelO, ...labelStyle }}>
        <Label text={ov.label ?? ""} />
      </div>
    </AbsoluteFill>
  );
};

export const OverhangShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.7, edit.duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const ovs = annotations as unknown as Overlay[];
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.22) 100%)" }} />
      {ovs.filter((o) => t >= o.from - 0.05 && t < o.to + 0.05).map((o, i) => (
        <OverlayView key={i} ov={o} frame={frame} />
      ))}
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
