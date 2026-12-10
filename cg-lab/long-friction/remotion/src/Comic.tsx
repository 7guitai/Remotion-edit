import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import script from "../../script2.json";
import tl from "../../data/timeline2.json";
import { SlideView } from "./FrictionLong";

const FONT = "'Noto Sans JP', sans-serif";
const INK = "#26231f";
const ZC = "#2f9e44", MC = "#d6336c";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Demo = { src: string; from: number; to: number };
type Line = { id: string; who: "z" | "m"; emo: string; text: string; slide: any; demo: Demo | "keep" | null; se: string[]; fx: string[]; pop: string | null; chapter: string };
const LINES = script.lines as unknown as Line[];
const T = tl.lines as { id: string; a: number; b: number; mouth: string }[];
const FPS = 24;
const SRC_N: Record<string, number> = { coins: 1313, polygon: 480, eggspin: 1030 };
const slideScale = (s: any, demo: boolean) => {
  const ty = s?.type ?? "";
  if (ty === "summary") return 0.95;
  if (ty === "title") return 0.95;
  if (ty === "big" && String(s.value).length > 4) return demo ? 0.62 : 1.0;
  if (ty === "formula" && String(s.f).length > 14) return demo ? 0.72 : 1.0;
  if (["table", "bars", "polys"].includes(ty)) return demo ? 0.8 : 1.1;
  if (["teeth", "graph", "wheel", "tip", "area", "egg", "twobox"].includes(ty)) return demo ? 0.85 : 1.2;
  return demo ? 0.95 : 1.35;
};
const pad = (n: number) => String(n).padStart(4, "0");

// スライドと実験映像は、指定がない行では前の行のものを続ける（アニメは最初の行から数える）
const RES = (() => {
  let slide: any = null, slideA = 0, demo: Demo | null = null, demoA = 0;
  return LINES.map((l, i) => {
    if (l.slide) { slide = l.slide; slideA = T[i].a; if (l.demo !== "keep" && !l.demo) demo = null; }
    if (l.demo === "keep") { /* そのまま */ } else if (l.demo) { demo = l.demo; demoA = T[i].a; }
    return { slide, slideA, demo, demoA };
  });
})();

const ZEMO: Record<string, string> = { normal: "normal", question: "question", wink: "wink", alert: "alert", happy: "happy", hirameki: "happy", think: "question" };
const MEMO: Record<string, string> = { normal: "normal", happy: "happy", think: "think", question: "think", alert: "happy", wink: "happy", hirameki: "happy" };

const talkingAt = (who: "z" | "m", t: number) => {
  for (let i = 0; i < T.length; i++) {
    if (LINES[i].who !== who) continue;
    if (t >= T[i].a && t <= T[i].b) { const k = Math.floor((t - T[i].a) * FPS); return T[i].mouth[k] === "1"; }
  }
  return false;
};
const lastLineOf = (who: "z" | "m", k: number) => { for (let i = k; i >= 0; i--) if (LINES[i].who === who) return i; return -1; };

const Char: React.FC<{ who: "z" | "m"; t: number; k: number }> = ({ who, t, k }) => {
  const frame = Math.round(t * FPS);
  const speaking = LINES[k].who === who;
  const li = lastLineOf(who, k);
  const emo = li >= 0 ? (who === "z" ? ZEMO : MEMO)[LINES[li].emo] ?? "normal" : "normal";
  const mouth = speaking && talkingAt(who, t) && Math.floor(frame / 3) % 2 === 0;
  const dir = who === "z" ? "zundamon-ahiru" : "metan-ahiru";
  const startF = Math.round((T[k].a - 0.1) * FPS);
  const hop = speaking ? spring({ frame: frame - startF, fps: FPS, config: { damping: 9, stiffness: 180 } }) : 1;
  const jump = speaking ? (1 - hop) * 40 : 0;
  const bob = speaking ? Math.sin(t * 9) * 4 : Math.sin(t * 2 + (who === "z" ? 0 : 1.5)) * 3;
  const big = ["alert"].includes(LINES[li]?.emo) && speaking ? 1.05 : 1;
  const h = who === "z" ? 600 : 650;
  return (
    <div style={{ position: "absolute", bottom: who === "z" ? -70 : -90, [who === "z" ? "left" : "right"]: who === "z" ? -20 : -30, height: h,
      transform: `translateY(${-jump + bob}px) scale(${big})`, transformOrigin: "bottom center", filter: speaking ? "none" : "brightness(0.9) saturate(0.85)" }}>
      <Img src={staticFile(`chars/${dir}/${emo}${mouth ? "_talk" : ""}.png`)} style={{ height: h, transform: who === "m" ? "none" : "none", filter: "drop-shadow(0 8px 10px rgba(0,0,0,0.25))" }} />
    </div>
  );
};

const Stripes: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ background: "#fff6d6" }}>
    <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(135deg, rgba(255,200,80,0.18) 0 40px, transparent 40px 80px)",
      backgroundPosition: `${(t * 30) % 113}px 0`, backgroundSize: "113px 113px" }} />
  </AbsoluteFill>
);

const SpeedLines: React.FC<{ seed: number; o: number }> = ({ seed, o }) => {
  const N = 70;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: o }}>
      {Array.from({ length: N }, (_, i) => {
        const a = (i / N) * Math.PI * 2 + ((seed * 13 + i * 7) % 10) * 0.004;
        const r1 = 430 + ((i * 37 + seed * 11) % 120), r2 = 1300, w = 4 + ((i * 17 + seed) % 9);
        const cx = 960, cy = 540;
        const p = (r: number, d: number) => `${cx + Math.cos(a + d) * r},${cy + Math.sin(a + d) * r}`;
        return <polygon key={i} points={`${p(r1, 0)} ${p(r2, w / 1300)} ${p(r2, -w / 1300)}`} fill="#222" />;
      })}
    </svg>
  );
};

const Outline: React.FC<{ text: string; size: number; color: string; stroke: string; sw: number; style?: React.CSSProperties }> = ({ text, size, color, stroke, sw, style }) => (
  <div style={{ fontSize: size, fontWeight: 900, color, WebkitTextStroke: `${sw}px ${stroke}`, paintOrder: "stroke fill", lineHeight: 1.25, ...style } as React.CSSProperties}>{text}</div>
);

const DemoPanel: React.FC<{ d: Demo; lt: number }> = ({ d, lt }) => {
  const st = Math.min(d.to, d.from + lt);
  const f = Math.max(1, Math.min(SRC_N[d.src], Math.floor(st * 24) + 1));
  const s = spring({ frame: Math.round(lt * FPS), fps: FPS, config: { damping: 12 } });
  return (
    <div style={{ position: "absolute", right: 34, top: 30, width: 370, height: 658, borderRadius: 22, overflow: "hidden", border: `6px solid ${INK}`,
      transform: `scale(${0.6 + 0.4 * s}) rotate(${(1 - s) * 6}deg)`, opacity: Math.min(1, s * 2), background: "#000" }}>
      <Img src={staticFile(`${d.src}/f${pad(f)}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <div style={{ position: "absolute", top: 12, left: 12, fontSize: 28, fontWeight: 900, color: "#fff", background: "#e03131", padding: "4px 14px", borderRadius: 10 }}>実験映像</div>
    </div>
  );
};

export const Comic: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = frame / FPS;
  let k = 0;
  for (let i = 0; i < T.length; i++) if (t >= T[i].a - 0.12) k = i;
  const line = LINES[k], tm = T[k], res = RES[k];
  const lt = t - tm.a;
  const fx = line.fx;
  const fL = Math.round(lt * FPS);
  // ボードのズーム（行の頭でポンと寄る）
  const zs = fx.includes("zoom") ? 1 + 0.06 * spring({ frame: fL, fps: FPS, config: { damping: 10, stiffness: 160 } }) : 1;
  const shake = fx.includes("shake") && lt < 0.45 ? [Math.sin(frame * 2.3) * 14 * (1 - lt / 0.45), Math.cos(frame * 3.1) * 10 * (1 - lt / 0.45)] : [0, 0];
  const linesO = fx.includes("lines") ? interpolate(lt, [0, 0.05, 0.9, 1.2], [0, 0.85, 0.85, 0], clamp) : 0;
  const flash = fx.includes("flash") ? interpolate(lt, [0, 0.05, 0.35], [0, 0.9, 0], clamp) : 0;
  const isChapter = line.slide && line.slide.type === "chapter";
  const wipe = isChapter ? interpolate(lt, [-0.12, 0.25, 0.55], [-1, 0, 1], clamp) : 2;
  const hasDemo = !!res.demo;
  const slideLt = t - res.slideA;
  // 字幕
  const subEnd = Math.min(tm.b + 0.35, T[k + 1] ? T[k + 1].a - 0.1 : 1e9);
  const subO = Math.min(interpolate(lt, [-0.12, 0.0], [0, 1], clamp), interpolate(subEnd - t, [0, 0.1], [0, 1], clamp));
  const col = line.who === "z" ? ZC : MC;
  const subSize = line.text.length > 34 ? 50 : line.text.length > 24 ? 56 : 62;
  // 反応の大文字
  const popS = line.pop ? spring({ frame: fL - 2, fps: FPS, config: { damping: 7, stiffness: 200 } }) : 0;
  const fadeIn = interpolate(frame, [0, 10], [0, 1], clamp), fadeOut = interpolate(frame, [durationInFrames - 30, durationInFrames - 1], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ fontFamily: FONT, opacity: Math.min(fadeIn, fadeOut), overflow: "hidden" }}>
      <Stripes t={t} />
      <AbsoluteFill style={{ transform: `translate(${shake[0]}px, ${shake[1]}px)` }}>
        {/* 章ラベル */}
        <div style={{ position: "absolute", top: 18, left: 30, display: "flex", alignItems: "center", gap: 12, background: INK, color: "#fff",
          fontSize: 30, fontWeight: 900, padding: "8px 24px", borderRadius: 30 }}>
          <span style={{ color: "#ffd43b" }}>●</span>{line.chapter}
        </div>
        {/* ボード */}
        <div style={{ position: "absolute", left: 300, top: 78, width: 1320, height: 724, background: "#fff", borderRadius: 34, border: `7px solid ${INK}`,
          boxShadow: "12px 14px 0 rgba(38,35,31,0.85)", transform: `scale(${zs})`, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, right: hasDemo ? 420 : 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div style={{ whiteSpace: "nowrap", transform: `scale(${slideScale(res.slide, hasDemo)})` }}><SlideView s={res.slide} lt={slideLt} /></div>
          </div>
          {hasDemo ? <DemoPanel d={res.demo!} lt={t - res.demoA} /> : null}
        </div>
        <SpeedLines seed={k} o={linesO} />
        {/* キャラ */}
        <Char who="z" t={t} k={k} />
        <Char who="m" t={t} k={k} />
        {/* 反応の大文字 */}
        {line.pop ? (
          <div style={{ position: "absolute", left: line.who === "z" ? 300 : undefined, right: line.who === "m" ? 300 : undefined, top: 640,
            transform: `scale(${popS}) rotate(${line.who === "z" ? -7 : 7}deg)`, transformOrigin: "center" }}>
            <Outline text={line.pop} size={104} color="#ffe066" stroke={INK} sw={18} />
          </div>
        ) : null}
        {/* 字幕 */}
        <div style={{ position: "absolute", left: 330, right: 330, bottom: 22, minHeight: 200, display: "flex", alignItems: "center", justifyContent: "center", opacity: subO }}>
          <Outline text={line.text} size={subSize} color="#fff" stroke={col} sw={9} style={{ textAlign: "center", textShadow: "0 4px 0 rgba(0,0,0,0.35)" }} />
        </div>
      </AbsoluteFill>
      {/* 章の切りかえワイプ */}
      {isChapter && wipe > -1 && wipe < 1 ? <div style={{ position: "absolute", inset: -200, background: "#ffd43b", transform: `translateX(${wipe * 2400}px) skewX(-15deg)` }} /> : null}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Audio src={staticFile("audio/mix2.wav")} />
    </AbsoluteFill>
  );
};
