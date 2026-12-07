import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import timeline from "../../data/timeline.json";

const FONT = "'Noto Sans JP', sans-serif";
const W = 1080;
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.7), 0 2px 6px rgba(0,0,0,0.55), 0 4px 22px rgba(0,0,0,0.45)";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ORANGE = "#ff7a2e", CYAN = "#5fd8ff", GOLD = "#ffd27a";

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

type TL = { hz: number; vol: number; act: number; dk: number };
const TLD = timeline as TL[];

const fade = (t: number, a: number, b: number, d = 0.25) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));
const pop = (t: number, a: number) => interpolate(t, [a, a + 0.18, a + 0.3], [0.6, 1.08, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

// ---------------------------------------------------------------- テロップ
const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: 230, left: 40, right: 40, textAlign: "center", fontFamily: FONT,
      fontWeight: 700, fontSize: 60, lineHeight: 1.38, letterSpacing: "0.02em", color: "#fff", whiteSpace: "pre-line",
      opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

// ---------------------------------------------------------------- 音の高さの表示（波の絵と Hz）
const Meter: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const d = TLD[Math.min(frame, TLD.length - 1)];
  const a = edit.tone_on - 0.2, b = edit.tone_off + 1.0;
  if (t < a || t > b) return null;
  // 説明の場面・名前の場面は場所をゆずる
  const hide = Math.max(d.dk, fade(t, 38.6, 46.0, 0.4));
  const o = fade(t, a, b, 0.4) * (1 - hide);
  if (o <= 0.01) return null;
  // 波の絵: 音が高いほど細かく（対数で）、音が大きいほど高く
  const cyc = 1.2 + 2.2 * Math.log2(d.hz / 220);
  const amp = 26 * Math.max(0.08, d.vol);
  const WW = 300, HH = 70;
  const pts: string[] = [];
  for (let i = 0; i <= 160; i++) {
    const x = (i / 160) * WW;
    const env = Math.sin((Math.PI * i) / 160);
    const y = HH / 2 - amp * env * Math.sin(2 * Math.PI * (cyc * i / 160) - t * 9);
    pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  }
  const hz = Math.round(d.hz / 10) * 10;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 210, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ display: "flex", alignItems: "center", gap: 26, padding: "14px 36px 16px", borderRadius: 60,
        background: "rgba(6,8,12,0.62)", border: "2px solid rgba(255,255,255,0.16)" }}>
        <svg width={WW} height={HH}>
          <polyline points={pts.join(" ")} fill="none" stroke={GOLD} strokeWidth={4} strokeLinejoin="round" strokeLinecap="round" />
        </svg>
        <div style={{ fontFamily: FONT, color: "#fff", textShadow: SHADOW, lineHeight: 1.0, textAlign: "right", minWidth: 250 }}>
          <div style={{ fontSize: 26, fontWeight: 700, opacity: 0.8, marginBottom: 8 }}>音の高さ</div>
          <div style={{ fontSize: 64, fontWeight: 900, fontVariantNumeric: "tabular-nums" }}>
            {hz.toLocaleString()}<span style={{ fontSize: 36, fontWeight: 700, marginLeft: 8 }}>Hz</span>
          </div>
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- 説明の色の見方
const Legend: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const d = TLD[Math.min(frame, TLD.length - 1)];
  const o = interpolate(d.dk, [0.3, 0.9], [0, 1], clamp);
  if (o <= 0.01) return null;
  const item = (col: string, text: string, line: boolean, delay: number) => (
    <div style={{ display: "flex", alignItems: "center", gap: 18, opacity: interpolate(t, [18.2 + delay, 18.6 + delay], [0, 1], clamp) }}>
      {line
        ? <div style={{ width: 54, height: 8, borderRadius: 4, background: col, boxShadow: `0 0 12px ${col}` }} />
        : <div style={{ width: 54, height: 38, borderRadius: 8, background: col, boxShadow: `0 0 14px ${col}` }} />}
      <div style={{ fontSize: 42, fontWeight: 900 }}>{text}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 200, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 18, padding: "24px 44px", borderRadius: 30,
        background: "rgba(6,8,12,0.66)", border: "2px solid rgba(255,255,255,0.16)", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
        {item(ORANGE, "大きくゆれる場所", false, 0.6)}
        {item(CYAN, "ゆれない線", true, 2.2)}
        <div style={{ fontSize: 26, fontWeight: 700, opacity: 0.75, marginTop: 4 }}>※ ゆれを大きく、ゆっくりにして見せています</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- 名前
const Title: React.FC<{ t: number }> = ({ t }) => {
  const a = 39.0, b = 45.8;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.4);
  const s = interpolate(t, [a, a + 0.5], [0.9, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 230, textAlign: "center", opacity: o, fontFamily: FONT,
      textShadow: SHADOW, transform: `scale(${s})` }}>
      <div style={{ display: "inline-block", padding: "18px 56px 26px", borderRadius: 26, background: "rgba(6,8,12,0.62)",
        border: `2px solid ${GOLD}66` }}>
        <div style={{ fontSize: 108, fontWeight: 900, color: GOLD, letterSpacing: "0.06em", lineHeight: 1.15 }}>クラドニ図形</div>
        <div style={{ fontSize: 32, fontWeight: 700, color: "#fff", opacity: 0.85, marginTop: 6 }}>
          E. F. F. クラドニ（1756–1827）が 1787 年に発表
        </div>
      </div>
    </div>
  );
};

const Chip: React.FC<{ t: number; a: number; b: number; children: React.ReactNode; bottom?: number; size?: number }> =
  ({ t, a, b, children, bottom = 230, size = 36 }) => {
    if (t < a || t > b) return null;
    return (
      <div style={{ position: "absolute", left: 0, right: 0, bottom, textAlign: "center", opacity: fade(t, a, b, 0.3) }}>
        <div style={{ display: "inline-block", padding: "10px 30px 12px", borderRadius: 30, background: "rgba(6,8,12,0.62)",
          border: "2px solid rgba(255,255,255,0.18)", color: "#fff", fontFamily: FONT, fontWeight: 700, fontSize: size,
          textShadow: SHADOW, transform: `scale(${pop(t, a)})` }}>{children}</div>
      </div>
    );
  };

export const ChladniShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const black = Math.max(interpolate(t, [0, 0.5], [1, 0], clamp), interpolate(t, [edit.duration - 0.8, edit.duration], [0, 1], clamp));
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 26%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.45) 100%)" }} />
      <Meter t={t} frame={frame} />
      <Legend t={t} frame={frame} />
      <Title t={t} />
      <Chip t={t} a={46.3} b={50.0}>バイオリンの表板・裏板の、けずり具合を確かめる</Chip>
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: black }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
