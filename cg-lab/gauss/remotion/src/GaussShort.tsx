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
const RED = "#ff5a4f";
const BLUE = "#4fb3ff";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const A = ann as unknown as Record<string, number[][]> & { speed: number[]; stage: number[]; radius: number[] };

type Shot = { id: string; start: number; end: number; kind: string; speed?: number };
const SHOTS = edit.shots as Shot[];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.start && t < s.end) ?? SHOTS[SHOTS.length - 1];

type Line = { id: string; text: string; start: number; end: number; y: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: 0.13, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.2) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));

const pt = (key: string, frame: number) => {
  const p = A[key][Math.min(frame, A[key].length - 1)];
  return [p[0] * W, p[1] * H];
};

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

// 再生の速さ
const Badge: React.FC<{ t: number }> = ({ t }) => {
  const s = shotAt(t);
  if (s.id === "A_hook") return null;
  const o = fade(t, s.start, s.end, 0.15);
  const text = s.kind === "freeze" ? "一時停止" : s.kind === "slow" ? `スロー 1/${Math.round(1 / s.speed!)}` : "実際の速さ";
  const col = s.kind === "drop" ? "#fff" : YELLOW;
  return (
    <div style={{ position: "absolute", left: 36, top: 470, opacity: o, fontFamily: FONT }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "8px 22px 10px", borderRadius: 18,
        background: "rgba(10,12,16,0.62)", border: "2px solid rgba(255,255,255,0.22)", color: col, fontWeight: 900, fontSize: 36 }}>
        <span style={{ fontSize: 26 }}>{s.kind === "freeze" ? "❚❚" : "▶"}</span>{text}
      </div>
    </div>
  );
};

// 速さのメーター（スローのカットだけ）と、通過した段
const Meter: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = shotAt(t);
  if (!["C_slow", "D_freeze", "E_slow8", "F_fly"].includes(s.id)) return null;
  const o = s.id === "F_fly" ? fade(t, s.start, 43.1, 0.15) : fade(t, s.start, s.end, 0.15);
  if (o <= 0) return null;
  const v = A.speed[frame] ?? 0;
  const k = A.stage[frame] ?? 0;
  const kmh = v * 3.6;
  const big = kmh >= 20;
  return (
    <div style={{ position: "absolute", right: 36, top: 470, opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ padding: "12px 26px 16px", borderRadius: 24, background: "rgba(10,12,16,0.66)", border: `2px solid ${big ? YELLOW : "rgba(255,255,255,0.25)"}`, width: 400 }}>
        <div style={{ fontSize: 28, fontWeight: 700, opacity: 0.9 }}>動いている玉の速さ</div>
        <div style={{ fontSize: 80, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.05, color: big ? YELLOW : "#fff" }}>
          <span style={{ fontSize: 36, marginRight: 8 }}>時速</span>{kmh.toFixed(1)}<span style={{ fontSize: 40, marginLeft: 6 }}>km</span>
        </div>
        <div style={{ display: "flex", gap: 8, marginTop: 10, alignItems: "center" }}>
          {Array.from({ length: 8 }, (_, i) => (
            <div key={i} style={{ width: 24, height: 24, borderRadius: 6, background: i < k ? YELLOW : "rgba(255,255,255,0.2)" }} />
          ))}
          <div style={{ fontSize: 26, fontWeight: 700, marginLeft: 8, whiteSpace: "nowrap" }}>{k}/8段</div>
        </div>
      </div>
    </div>
  );
};

const Arrow: React.FC<{ x: number; y: number; dx: number; dy: number; len: number; col: string; w: number; g: number }> = ({ x, y, dx, dy, len, col, w, g }) => {
  if (g <= 0) return null;
  const L = len * g;
  const x2 = x + dx * L, y2 = y + dy * L;
  const head = Math.min(w * 2.4, L * 0.5);
  const nx = -dy, ny = dx;
  return (
    <g>
      <line x1={x} y1={y} x2={x2 - dx * head * 0.6} y2={y2 - dy * head * 0.6} stroke={col} strokeWidth={w} strokeLinecap="round" />
      <polygon points={`${x2 + dx * 4},${y2 + dy * 4} ${x2 - dx * head + nx * head * 0.7},${y2 - dy * head + ny * head * 0.7} ${x2 - dx * head - nx * head * 0.7},${y2 - dy * head - ny * head * 0.7}`} fill={col} />
    </g>
  );
};

const Tag: React.FC<{ x: number; y: number; text: string; col: string; g: number; anchor?: "left" | "right" | "center" }> = ({ x, y, text, col, g, anchor = "center" }) => (
  <div style={{ position: "absolute", top: y, left: x, opacity: g, transform: `translate(${anchor === "center" ? "-50%" : anchor === "right" ? "-100%" : "0"}, -50%) translateY(${(1 - g) * 10}px)`,
    whiteSpace: "pre", textAlign: "center", padding: "6px 18px 8px", borderRadius: 14, background: "rgba(10,12,16,0.76)", border: `3px solid ${col}`,
    color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 38, lineHeight: 1.25 }}>
    {text}
  </div>
);

// C: 引き寄せる力（玉が磁石に近いほど大きい）
const Pull: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = SHOTS.find((x) => x.id === "C_slow")!;
  const from = 12.4, to = 16.0;
  if (t < from || t > to + 0.3) return null;
  const o = fade(t, from, to + 0.3, 0.25);
  const [bx, by] = pt("b0", frame);
  const [mx, my] = pt("mag0", frame);
  const d = Math.hypot(mx - bx, my - by) || 1;
  const dx = (mx - bx) / d, dy = (my - by) / d;
  const near = interpolate(t, [from, to], [0.35, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const r = (A.radius[frame] ?? 0.01) * H;
  void s;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}>
        <Arrow x={bx - dx * 80} y={by - r - 46} dx={dx} dy={dy} len={60 + 140 * near} col={RED} w={14} g={1} />
      </svg>
      <Tag x={Math.max(190, Math.min(890, bx))} y={by - r - 130} text="磁石が引っぱる" col={RED} g={1} />
    </div>
  );
};

// D: 一時停止の説明
const Explain: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = SHOTS.find((x) => x.id === "D_freeze")!;
  if (t < s.start || t > s.end) return null;
  const o = fade(t, s.start, s.end, 0.25);
  const [b0x, b0y] = pt("b0", frame);
  const [mx, my] = pt("mag0", frame);
  const [b1x, b1y] = pt("b1", frame);
  const [b2x, b2y] = pt("b2", frame);
  const r = (A.radius[frame] ?? 0.01) * H;
  const d = Math.hypot(b2x - b0x, b2y - b0y) || 1;
  const dx = (b2x - b0x) / d, dy = (b2y - b0y) / d;
  // 勢いが通りぬける光（b0 → 磁石 → b1 → b2 をくり返す）
  const p1 = 17.8, p2 = 22.0;
  const showPulse = t >= p1 && t < p2;
  const ph = Math.max(0, ((t - p1) / 1.3) % 1);
  const path = [[b0x, b0y], [mx, my], [b1x, b1y], [b2x, b2y]];
  const seg = ph * 3, si = Math.max(0, Math.min(2, Math.floor(seg))), su = seg - si;
  const px = path[si][0] + (path[si + 1][0] - path[si][0]) * su;
  const py = path[si][1] + (path[si + 1][1] - path[si][1]) * su;
  const gW = interpolate(t, [22.2, 22.8], [0, 1], clamp) * interpolate(t, [26.4, 26.7], [1, 0], clamp);
  const gF = interpolate(t, [26.6, 27.2], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}>
        {showPulse && (
          <g>
            <polyline points={path.map((p) => p.join(",")).join(" ")} stroke="rgba(255,210,31,0.45)" strokeWidth={8} fill="none" strokeDasharray="4 14" strokeLinecap="round" />
            <circle cx={px} cy={py} r={r * 0.7 + 10} fill="rgba(255,210,31,0.35)" />
            <circle cx={px} cy={py} r={r * 0.35 + 6} fill={YELLOW} />
          </g>
        )}
        <Arrow x={b0x - dx * (r + 120)} y={b0y - dy * (r + 120) } dx={dx} dy={dy} len={100} col={RED} w={16} g={gW} />
        <Arrow x={b2x + dx * (r + 60)} y={b2y + dy * (r + 60)} dx={-dx} dy={-dy} len={34} col={BLUE} w={9} g={gW} />
        <Arrow x={b2x + dx * (r + 14)} y={b2y + dy * (r + 14)} dx={dx} dy={dy} len={230} col={YELLOW} w={18} g={gF} />
      </svg>
      {showPulse && <Tag x={(mx + b1x) / 2} y={Math.min(my, b1y) - r - 110} text="勢いが通りぬける" col={YELLOW} g={interpolate(t, [p1, p1 + 0.4], [0, 1], clamp)} />}
      <Tag x={b0x} y={b0y + r + 110} text={"くっついている\n→ 強く引かれる"} col={RED} g={gW} />
      <Tag x={b2x} y={b2y + r + 110} text={"離れている\n→ 引き戻す力が弱い"} col={BLUE} g={gW} />
      <Tag x={Math.max(190, Math.min(890, b2x + dx * 120))} y={b2y + r + 120} text="速いまま飛び出す" col={YELLOW} g={gF} />
    </div>
  );
};

// F: 飛んでいく玉の目印と、着いた場所
const Fly: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = SHOTS.find((x) => x.id === "F_fly")!;
  if (t < s.start || t > s.end) return null;
  const o = fade(t, s.start, s.end, 0.2);
  const [x, y] = pt("act", frame);
  const r = (A.radius[frame] ?? 0.01) * H;
  const landT = 42.92;
  const gL = interpolate(t, [landT, landT + 0.4], [0, 1], clamp);
  const [lx, ly] = pt("land", frame);
  const [tx, ty] = pt("landTop", frame);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {t < landT + 0.6 && <circle cx={x} cy={y} r={r + 26} fill="none" stroke={YELLOW} strokeWidth={6} opacity={0.95} />}
        {gL > 0 && (
          <g opacity={gL}>
            <ellipse cx={lx} cy={ly} rx={46} ry={14} fill="none" stroke={RED} strokeWidth={6} />
            <line x1={tx} y1={ty - 120} x2={lx} y2={ly - 18} stroke={RED} strokeWidth={6} strokeLinecap="round" />
          </g>
        )}
      </svg>
      {gL > 0 && <Tag x={Math.max(190, Math.min(890, tx))} y={ty - 180} text={"机のはしから\n3.1m"} col={RED} g={gL} />}
    </div>
  );
};

// G: まとめ
const Summary: React.FC<{ t: number }> = ({ t }) => {
  const from = 49.9, to = 55.2;
  if (t < from || t > to) return null;
  const g = interpolate(t, [from, from + 0.5], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const o = Math.min(g, interpolate(t, [to - 0.3, to], [1, 0], clamp));
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 1330, opacity: o, transform: `scale(${0.92 + 0.08 * g})`, textAlign: "center",
      fontFamily: FONT, padding: "18px 20px 22px", borderRadius: 28, background: "rgba(10,12,16,0.78)", border: `3px solid ${YELLOW}`, color: "#fff" }}>
      <div style={{ fontSize: 38, fontWeight: 700 }}>磁石と鉄の玉 8組で</div>
      <div style={{ fontSize: 64, fontWeight: 900, marginTop: 2 }}>
        時速1km <span style={{ color: YELLOW }}>→ 時速28km</span>
      </div>
    </div>
  );
};

export const GaussShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.3) 100%)" }} />
      <Pull t={t} frame={frame} />
      <Explain t={t} frame={frame} />
      <Fly t={t} frame={frame} />
      <Meter t={t} frame={frame} />
      <Badge t={t} />
      <Summary t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
