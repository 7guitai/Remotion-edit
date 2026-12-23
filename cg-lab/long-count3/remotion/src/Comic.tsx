import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import script from "../../script2.json";
import tl from "../../data/timeline2.json";
import { SlideView } from "./FrictionLong";

const FONT = "'Noto Sans JP', sans-serif";
const INK = "#26231f";
const ZC = "#2b8a3e", MC = "#c2255c";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Demo = { src: string; from: number; to: number; rate?: number };
type Line = { id: string; who: "z" | "m"; emo: string; text: string; slide: any; demo: Demo | "keep" | null; se: string[]; fx: string[]; pop: string | null; chapter: string };
const LINES = script.lines as unknown as Line[];
const T = tl.lines as { id: string; a: number; b: number; mouth: string }[];
const SRC_N: Record<string, number> = { cups: 362, marbles: 351 };
const pad = (n: number) => String(n).padStart(4, "0");

// スライド・実験映像の解決（指定がない行は前を続ける。"at":"end" のスライドは行の終わりに出す＝答えの後出し）
const RES = (() => {
  let slide: any = null, slideA = 0, demo: Demo | null = null, demoA = 0, panelA = 0;
  return LINES.map((l, i) => {
    const prev = { slide, slideA };
    if (l.slide) {
      const cont = l.slide.cont && slide && slide.type === l.slide.type;
      slide = l.slide; slideA = cont ? slideA : l.slide.at === "end" ? T[i].b - 0.5 : typeof l.slide.at === "number" ? T[i].a + l.slide.at : T[i].a;
      if (l.demo !== "keep" && !l.demo) demo = null;
    }
    if (l.demo === "keep") { /* 続ける */ } else if (l.demo) {
      if (!demo) panelA = T[i].a;   // 実験映像が続くときは枠を入れ直さない
      demo = l.demo; demoA = T[i].a;
    }
    return { slide, slideA, prev, demo, demoA, panelA };
  });
})();
const CHSTART = new Set(LINES.map((l, i) => (i > 0 && l.chapter !== LINES[i - 1].chapter ? i : -1)).filter((i) => i >= 0));

const ZEMO: Record<string, string> = { normal: "normal", question: "question", wink: "wink", alert: "alert", happy: "happy", hirameki: "happy", think: "question" };
const MEMO: Record<string, string> = { normal: "normal", happy: "happy", think: "think", question: "think", alert: "happy", wink: "happy", hirameki: "happy" };

// 中身の大きさを測って、枠に収まるように縮める（見切れ防止）
const FitBox: React.FC<{ maxW: number; maxH: number; cap: number; children: React.ReactNode }> = ({ maxW, maxH, cap, children }) => {
  const ref = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.transform = "none";
    const w = el.offsetWidth, h = el.offsetHeight;
    const s = Math.min(cap, maxW / Math.max(1, w), maxH / Math.max(1, h));
    el.style.transform = `scale(${s})`;
  });
  return <div ref={ref} style={{ display: "inline-block", width: "max-content", flexShrink: 0, whiteSpace: "nowrap", transformOrigin: "center center" }}>{children}</div>;
};

// 字幕の改行：句読点 > 助詞のあと、の順で、なるべく半分に分ける。数字・英字・「……」の途中では切らない
const NOSTART = "ぁぃぅぇぉゃゅょっーァィゥェォャュョッ、。！？…」）";
const isAlnum = (c: string) => /[0-9A-Za-z.%０-９]/.test(c);
const breakJP = (s: string, max: number): string[] => {
  if (s.includes("\n")) return s.split("\n");
  if (s.length <= max) return [s];
  const mid = s.length / 2;
  const okPos = (c: number) => c > 0 && c < s.length && !NOSTART.includes(s[c]) && !(isAlnum(s[c - 1]) && isAlnum(s[c])) && s[c - 1] !== "…";
  const pick = (cands: number[]) => cands.filter((c) => okPos(c) && c <= max + 1 && s.length - c <= max + 1).sort((x, y) => Math.abs(x - mid) - Math.abs(y - mid))[0];
  const p1: number[] = [], p2: number[] = [];
  for (let i = 0; i < s.length - 1; i++) {
    if ("、。！？」".includes(s[i]) || (s[i] === "…" && s[i + 1] !== "…")) p1.push(i + 1);
    if ("はがをにでとものへやねよ".includes(s[i]) && !"はがをにでともの".includes(s[i + 1])) p2.push(i + 1);
  }
  const c = pick(p1) ?? pick(p2) ?? Math.ceil(mid);
  return [s.slice(0, c), s.slice(c)];
};

// 表情記号（ツッコミの怒りマーク、ボケの汗、驚きの！！）
const Mark: React.FC<{ kind: "anger" | "sweat" | "bang"; x: number; y: number; lt: number }> = ({ kind, x, y, lt }) => {
  const s = Math.min(1, Math.max(0, lt * 6));
  const pulse = 1 + 0.08 * Math.sin(lt * 18);
  if (kind === "anger") return (
    <svg width={150} height={150} viewBox="-75 -75 150 150" style={{ position: "absolute", left: x, top: y, transform: `scale(${s * pulse})`, zIndex: 7 }}>
      {[0, 90, 180, 270].map((r) => <path key={r} transform={`rotate(${r})`} d="M 12 -12 Q 22 -40 48 -46 M 12 -12 Q 40 -22 46 -48" stroke="#e03131" strokeWidth={13} fill="none" strokeLinecap="round" />)}
    </svg>);
  if (kind === "sweat") return (
    <svg width={90} height={130} viewBox="0 0 90 130" style={{ position: "absolute", left: x, top: y + lt * 30, opacity: s, zIndex: 7 }}>
      <path d="M45 8 C 30 45 12 70 12 90 A 33 33 0 0 0 78 90 C 78 70 60 45 45 8 Z" fill="#74c0fc" stroke="#1971c2" strokeWidth={6} />
      <ellipse cx={34} cy={88} rx={8} ry={14} fill="#fff" opacity={0.8} />
    </svg>);
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `scale(${s}) rotate(12deg)`, zIndex: 7, fontSize: 120, fontWeight: 900, color: "#ffd43b",
      WebkitTextStroke: "10px #1b1b1b", paintOrder: "stroke fill" } as React.CSSProperties}>！！</div>);
};

const Char: React.FC<{ who: "z" | "m"; t: number; k: number; fps: number }> = ({ who, t, k, fps }) => {
  const frame = Math.round(t * fps);
  const speaking = LINES[k].who === who;
  let li = -1;
  for (let i = k; i >= 0; i--) if (LINES[i].who === who) { li = i; break; }
  const emo = li >= 0 ? (who === "z" ? ZEMO : MEMO)[LINES[li].emo] ?? "normal" : "normal";
  let open = false;
  if (speaking && t >= T[k].a && t <= T[k].b) {
    const m = T[k].mouth[Math.floor((t - T[k].a) * 24)] === "1";
    open = m && Math.floor(frame / 3) % 2 === 0;
  }
  const dir = who === "z" ? "zundamon-ahiru" : "metan-ahiru";
  const startF = Math.round((T[k].a - 0.08) * fps);
  const hop = speaking ? spring({ frame: frame - startF, fps, config: { damping: 9, stiffness: 200 } }) : 1;
  const jump = speaking ? (1 - hop) * 50 : 0;
  const bob = speaking ? Math.sin(t * 10) * 5 : Math.sin(t * 2 + (who === "z" ? 0 : 1.5)) * 3;
  const h = who === "z" ? 820 : 900;
  const surprise = speaking && LINES[k].emo === "alert" ? 1.06 : 1;
  return (
    <div style={{ position: "absolute", bottom: who === "z" ? -280 : -330, [who === "z" ? "left" : "right"]: who === "z" ? -40 : -60, height: h,
      transform: `translateY(${-jump + bob}px) scale(${surprise})`, transformOrigin: "bottom center", filter: speaking ? "none" : "brightness(0.8)" }}>
      <Img src={staticFile(`chars/${dir}/${emo}${open ? "_talk" : ""}.png`)} style={{ height: h, filter: "drop-shadow(0 10px 12px rgba(0,0,0,0.3))" }} />
    </div>
  );
};

const Stripes: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ background: "#fff3c4" }}>
    <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(135deg, rgba(255,190,60,0.22) 0 40px, transparent 40px 80px)",
      backgroundPosition: `${(t * 30) % 113}px 0`, backgroundSize: "113px 113px" }} />
  </AbsoluteFill>
);

const SpeedLines: React.FC<{ seed: number; o: number }> = ({ seed, o }) => {
  const N = 80;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: o }}>
      {Array.from({ length: N }, (_, i) => {
        const a = (i / N) * Math.PI * 2 + (((seed * 13 + i * 7) % 10) - 5) * 0.006;
        const r1 = 470 + ((i * 37 + seed * 11) % 140), r2 = 1400, w = 5 + ((i * 17 + seed) % 10);
        const p = (r: number, d: number) => `${960 + Math.cos(a + d) * r},${540 + Math.sin(a + d) * r}`;
        return <polygon key={i} points={`${p(r1, 0)} ${p(r2, w / 1400)} ${p(r2, -w / 1400)}`} fill="#1b1b1b" />;
      })}
    </svg>
  );
};

const Outline: React.FC<{ text: string; size: number; color: string; stroke: string; sw: number; outer?: string }> = ({ text, size, color, stroke, sw, outer }) => (
  <div style={{ position: "relative", fontSize: size, fontWeight: 900, lineHeight: 1.22, whiteSpace: "nowrap" }}>
    {outer ? <div style={{ position: "absolute", inset: 0, color: outer, WebkitTextStroke: `${sw + 10}px ${outer}` } as React.CSSProperties}>{text}</div> : null}
    <div style={{ position: "absolute", inset: 0, color: stroke, WebkitTextStroke: `${sw}px ${stroke}` } as React.CSSProperties}>{text}</div>
    <div style={{ position: "relative", color }}>{text}</div>
  </div>
);

const frameOf = (d: Demo, lt: number) => {
  const span = Math.max(0.1, d.to - d.from);
  const run = lt * (d.rate ?? 1);
  const st = Math.min(d.to, d.from + run);
  return Math.max(1, Math.min(SRC_N[d.src], Math.floor(st * 24) + 1));
};

export const Comic: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  let k = 0;
  for (let i = 0; i < T.length; i++) if (t >= T[i].a - (CHSTART.has(i) ? 0 : 0.1)) k = i;
  const line = LINES[k], tm = T[k], res = RES[k];
  const lt = t - tm.a;
  const fx = line.fx;
  const flt = lt - ((line as any).fxat ?? 0);
  const fL = Math.round(lt * fps);
  const zs = fx.includes("zoom") ? 1 + 0.05 * spring({ frame: fL, fps, config: { damping: 10, stiffness: 160 } }) : 1;
  const sh = fx.includes("shake") && flt >= 0 && flt < 0.45 ? 1 - flt / 0.45 : 0;
  const shake = [Math.sin(frame * 2.3) * 16 * sh, Math.cos(frame * 3.1) * 12 * sh];
  const linesO = fx.includes("lines") ? interpolate(flt, [0, 0.05, 0.9, 1.2], [0, 0.85, 0.85, 0], clamp) : 0;
  const flash = fx.includes("flash") ? interpolate(lt, [0, 0.05, 0.35], [0, 0.9, 0], clamp) : 0;
  let wj = -1;
  CHSTART.forEach((j) => { if (Math.abs(t - T[j].a) < 0.4) wj = j; });
  const wipeOn = wj >= 0;
  const wipe = wipeOn ? interpolate(t - T[wj].a, [-0.35, -0.07, 0.07, 0.35], [-1, 0, 0, 1], clamp) : 2;
  // スライド（後出しの場合は、出るまで前のスライドを見せる）
  const showPrev = res.slide && (res.slide.at === "end" || typeof res.slide.at === "number") && t < res.slideA;
  const slide = showPrev ? res.prev.slide : res.slide;
  const slideLt = t - (showPrev ? res.prev.slideA : res.slideA) + 0.2;
  const slideKey = `${showPrev ? "p" : "c"}-${k}-${slide?.type}`;
  const demo = res.demo;
  const demoLt = t - res.demoA;
  const dIn = demo ? spring({ frame: Math.round((t - res.panelA) * fps), fps, config: { damping: 13 } }) : 0;
  // 字幕
  const subEnd = Math.min(tm.b + 0.3, T[k + 1] ? T[k + 1].a - 0.1 : 1e9);
  const subO = Math.min(interpolate(lt, [-0.1, 0.0], [0, 1], clamp), interpolate(subEnd - t, [0, 0.08], [0, 1], clamp));
  const col = line.who === "z" ? ZC : MC;
  const rows = breakJP(line.text, 22);
  const subSize = Math.min(rows.length > 2 ? 50 : 64, Math.floor(1180 / Math.max(...rows.map((r) => r.length))));
  const popS = line.pop ? spring({ frame: Math.round(flt * fps) - 2, fps, config: { damping: 14, stiffness: 220 } }) : 0;
  const fadeOut = interpolate(frame, [durationInFrames - 30, durationInFrames - 1], [1, 0], clamp);
  const df = demo ? frameOf(demo, demoLt) : 1;
  return (
    <AbsoluteFill style={{ fontFamily: FONT, opacity: fadeOut, overflow: "hidden" }}>
      <Stripes t={t} />
      {demo ? (
        <AbsoluteFill style={{ opacity: Math.min(1, dIn * 1.5) }}>
          <Img src={staticFile(`${demo.src}/f${pad(df)}.png`)} style={{ position: "absolute", left: -100, top: -600, width: 2120, height: 2400, objectFit: "cover", filter: "blur(28px) brightness(0.75)" }} />
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill style={{ transform: `translate(${shake[0]}px, ${shake[1]}px)` }}>
        <div style={{ position: "absolute", top: 18, left: 26, display: "flex", alignItems: "center", gap: 12, background: INK, color: "#fff",
          fontSize: 30, fontWeight: 900, padding: "8px 24px", borderRadius: 30, zIndex: 5 }}>
          <span style={{ color: "#ffd43b" }}>●</span>{line.chapter}
        </div>
        {demo ? (
          <>
            {/* 実験映像を主役に：縦の映像を画面の高さいっぱいに */}
            <div style={{ position: "absolute", left: 1030, top: 172, width: 494, height: 878, borderRadius: 26, overflow: "hidden", border: `7px solid #fff`,
              boxShadow: "0 18px 40px rgba(0,0,0,0.45)", transform: `scale(${(0.75 + 0.25 * dIn) * zs}) rotate(${(1 - dIn) * 5}deg)` }}>
              <Img src={staticFile(`${demo.src}/f${pad(df)}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
              <div style={{ position: "absolute", top: 14, right: 14, fontSize: 30, fontWeight: 900, color: "#fff", background: "#e03131", padding: "4px 16px", borderRadius: 10 }}>
                {((demo.rate ?? 1) < 1 && !(demo as any).quiet) || (demo as any).slow ? "スロー" : "実験映像"}
              </div>
            </div>
            {slide ? (
              <div style={{ position: "absolute", left: 350, top: 165, width: 650, height: 590, background: "rgba(255,255,255,0.96)", borderRadius: 30, border: `6px solid ${INK}`,
                boxShadow: "10px 12px 0 rgba(38,35,31,0.85)", display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
                <FitBox key={slideKey} maxW={610} maxH={540} cap={1.0}><SlideView s={slide} lt={slideLt} /></FitBox>
              </div>
            ) : null}
          </>
        ) : (
          <div style={{ position: "absolute", left: 340, top: 160, width: 1240, height: 650, background: "#fff", borderRadius: 34, border: `7px solid ${INK}`,
            boxShadow: "12px 14px 0 rgba(38,35,31,0.85)", transform: `scale(${zs})`, display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
            <FitBox key={slideKey} maxW={1170} maxH={590} cap={1.35}><SlideView s={slide} lt={slideLt} /></FitBox>
          </div>
        )}
        <SpeedLines seed={k} o={linesO} />
        <Char who="z" t={t} k={k} fps={fps} />
        <Char who="m" t={t} k={k} fps={fps} />
        {line.who === "m" && line.se.includes("tsukkomi") ? <Mark kind="anger" x={1560} y={300} lt={lt} /> : null}
        {line.who === "m" && line.se.includes("tsukkomi") ? <Mark kind="sweat" x={290} y={330} lt={lt} /> : null}
        {line.who === "z" && line.emo === "alert" ? <Mark kind="bang" x={30} y={330} lt={lt} /> : null}
        {line.pop ? (
          <div style={{ position: "absolute", left: 0, right: 0, top: 34, display: "flex", justifyContent: "center", zIndex: 6 }}>
            <div style={{ transform: `scale(${popS}) rotate(${line.who === "z" ? -2 : 2}deg)` }}>
              <Outline text={line.pop} size={Math.min(82, Math.floor(860 / line.pop.length))} color="#ffe066" stroke={line.who === "z" ? ZC : MC} sw={16} outer="#1b1b1b" />
            </div>
          </div>
        ) : null}
        <div style={{ position: "absolute", left: 300, right: 300, bottom: 26, display: "flex", flexDirection: "column", alignItems: "center", opacity: subO }}>
          <div style={{ background: "rgba(255,255,255,0.9)", border: `6px solid ${col}`, borderRadius: 26, padding: "12px 34px", boxShadow: "0 8px 0 rgba(0,0,0,0.25)" }}>
            {rows.map((r, i) => (
              <div key={i} style={{ fontSize: subSize, fontWeight: 900, color: INK, lineHeight: 1.3, textAlign: "center", whiteSpace: "nowrap" }}>{r}</div>
            ))}
          </div>
        </div>
      </AbsoluteFill>
      {wipeOn && wipe > -1 && wipe < 1 ? (
        <div style={{ position: "absolute", inset: -300, background: "#ffd43b", transform: `translateX(${wipe * 2600}px) skewX(-15deg)`, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontSize: 120, fontWeight: 900, color: INK }}>{LINES[wj >= 0 ? wj : k].chapter.replace(/^\d+ /, "")}</div>
        </div>
      ) : null}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Audio src={staticFile("audio/mix2.wav")} />
    </AbsoluteFill>
  );
};
