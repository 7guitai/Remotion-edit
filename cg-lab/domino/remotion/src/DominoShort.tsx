import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import annotations from "../../data/annotations.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");

type Line = { id: string; text: string; start: number; end: number; y: number };

// ナレーションの開始時刻・長さからテロップの表示区間を作る（次の行が始まるまで、または読み終わり+0.35秒）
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
        textShadow:
          "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)",
      }}
    >
      {line.text}
    </div>
  );
};

type Pt = { f: number; bottom: number[]; top: number[] };

// ドミノの縦の辺に沿って描く寸法線（3D の位置に追従）
const Dimension: React.FC<{ frame: number; rows: Pt[]; label: string; side: -1 | 1; startF: number; endF: number }> = ({
  frame,
  rows,
  label,
  side,
  startF,
  endF,
}) => {
  const { width, height } = useVideoConfig();
  const r = rows.find((x) => x.f === frame + 1);
  if (!r) return null;
  const local = frame + 1 - startF;
  const draw = interpolate(local, [10, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const fade = interpolate(endF - (frame + 1), [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b = { x: r.bottom[0] * width, y: r.bottom[1] * height };
  const tp = { x: r.top[0] * width, y: r.top[1] * height };
  // 辺の法線方向に少し離す
  const dx = tp.x - b.x, dy = tp.y - b.y;
  const len = Math.hypot(dx, dy);
  const nx = (-dy / len) * side, ny = (dx / len) * side;
  const off = 58;
  const B = { x: b.x + nx * off, y: b.y + ny * off };
  const T = { x: tp.x + nx * off, y: tp.y + ny * off };
  const cx = (B.x + T.x) / 2, cy = (B.y + T.y) / 2;
  // 中心から上下に伸びる
  const P1 = { x: cx + (B.x - cx) * draw, y: cy + (B.y - cy) * draw };
  const P2 = { x: cx + (T.x - cx) * draw, y: cy + (T.y - cy) * draw };
  const tick = 16 * draw;
  const ux = (dx / len), uy = (dy / len);
  const tx = -uy, ty = ux;
  const labelOpacity = interpolate(local, [20, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * fade;
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={width} height={height} style={{ position: "absolute", filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.5))" }}>
        <line x1={P1.x} y1={P1.y} x2={P2.x} y2={P2.y} stroke="white" strokeWidth={3.5} strokeLinecap="round" />
        {[P1, P2].map((p, i) => (
          <line key={i} x1={p.x - tx * tick} y1={p.y - ty * tick} x2={p.x + tx * tick} y2={p.y + ty * tick} stroke="white" strokeWidth={3.5} strokeLinecap="round" />
        ))}
      </svg>
      <div
        style={{
          position: "absolute",
          left: cx + nx * 30,
          top: cy,
          transform: `translate(${side === 1 ? "0" : "-100%"}, -50%) translateX(${side === 1 ? 12 : -12}px)`,
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 50,
          color: "#fff",
          opacity: labelOpacity,
          whiteSpace: "nowrap",
          textShadow: "0 0 3px rgba(0,0,0,0.6), 0 2px 10px rgba(0,0,0,0.45)",
        }}
      >
        {label}
      </div>
    </AbsoluteFill>
  );
};

const shot = (id: string) => edit.shots.find((s) => s.id === id)!;

export const DominoShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const c1 = shot("C1_tiny"), c2 = shot("C2_giant");
  const f = (s: number) => Math.round(s * fps) + 1;
  const endFade = interpolate(t, [edit.duration - 0.8, edit.duration], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      {/* ごく弱いビネット */}
      <AbsoluteFill
        style={{ background: "radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.22) 100%)" }}
      />
      {t >= c1.start && t < c1.end && (
        <Dimension frame={frame} rows={(annotations as Record<string, Pt[]>)["C1_tiny"]} label="1.5cm" side={1} startF={f(c1.start)} endF={Math.round(c1.end * fps)} />
      )}
      {t >= c2.start && t < c2.end && (
        <Dimension frame={frame} rows={(annotations as Record<string, Pt[]>)["C2_giant"]} label="約2m" side={1} startF={f(c2.start)} endF={Math.round(c2.end * fps)} />
      )}
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
