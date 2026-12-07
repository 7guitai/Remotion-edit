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

type Line = { id: string; text: string; start: number; end: number; y: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: n.y ?? 0.13, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.2) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));

const pt = (key: string, frame: number) => {
  const a = (ann as Record<string, number[][]>)[key];
  const p = a[Math.min(frame, a.length - 1)];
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

// 筒の名札（空気あり／空気なし）
const Tags: React.FC<{ t: number; frame: number }> = ({ t, frame }) => (
  <>
    {(edit.tags as { from: number; to: number; tube: string; text: string }[]).map((g, i) => {
      if (t < g.from || t > g.to) return null;
      const o = fade(t, g.from, g.to, 0.25);
      const [x, y] = pt(g.tube === "air" ? "airLow" : "vacLow", frame);
      const vac = g.tube === "vac";
      return (
        <div key={i} style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)", opacity: o, whiteSpace: "nowrap",
          padding: "8px 24px 10px", borderRadius: 999, fontFamily: FONT, fontWeight: 900, fontSize: 42,
          background: vac ? "rgba(79,179,255,0.92)" : "rgba(255,255,255,0.92)", color: "#0d1117", boxShadow: "0 4px 16px rgba(0,0,0,0.35)" }}>
          {g.text}
        </div>
      );
    })}
  </>
);

// 気圧（空気なしの筒の中）
const pressure = (t: number) => {
  const p = edit.pump;
  if (t < p.start) return p.p0;
  return p.floor + (p.p0 - p.floor) * Math.exp(-(t - p.start) / p.tau);
};

const Gauge: React.FC<{ t: number }> = ({ t }) => {
  const { from, to } = edit.gauge;
  if (t < from || t > to) return null;
  const o = fade(t, from, to, 0.25);
  const p = pressure(t);
  const pct = (p / 1013) * 100;
  const pStr = p >= 100 ? p.toFixed(0) : p >= 10 ? p.toFixed(1) : p >= 1 ? p.toFixed(2) : p.toFixed(2);
  const pctStr = pct >= 10 ? pct.toFixed(0) : pct >= 1 ? pct.toFixed(1) : pct >= 0.1 ? pct.toFixed(2) : pct.toFixed(3);
  // 空気の量のバー（対数: 100% → 0.001%）
  const bar = Math.max(0, Math.min(1, (Math.log10(pct) + 3) / 5));
  const pumping = t >= edit.pump.start && t < edit.pump.end;
  return (
    <div style={{ position: "absolute", right: 36, top: 470, opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
      <div style={{ padding: "14px 26px 18px", borderRadius: 24, background: "rgba(10,12,16,0.66)", border: "2px solid rgba(79,179,255,0.55)", width: 420 }}>
        <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.92 }}>筒の中の空気 {pumping ? <span style={{ color: BLUE }}>● 吸い出し中</span> : null}</div>
        <div style={{ fontSize: 72, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.1, color: pct < 1 ? BLUE : "#fff" }}>
          {pctStr}<span style={{ fontSize: 42, marginLeft: 6 }}>%</span>
        </div>
        <div style={{ height: 14, borderRadius: 7, background: "rgba(255,255,255,0.18)", marginTop: 6, overflow: "hidden" }}>
          <div style={{ width: `${bar * 100}%`, height: "100%", background: pct < 1 ? BLUE : "#fff", borderRadius: 7 }} />
        </div>
        <div style={{ fontSize: 28, fontWeight: 700, marginTop: 8, opacity: 0.85, fontVariantNumeric: "tabular-nums" }}>気圧 {pStr} hPa</div>
      </div>
    </div>
  );
};

// 再生の速さ
const Speed: React.FC<{ t: number }> = ({ t }) => {
  const sp = (edit.speed as { from: number; to: number; slow?: string; freeze?: boolean }[]).find((s) => t >= s.from && t < s.to);
  if (!sp) return null;
  const o = fade(t, sp.from, sp.to, 0.15);
  const text = sp.freeze ? "一時停止" : sp.slow ? `スロー ${sp.slow}` : "実際の速さ";
  const col = sp.freeze || sp.slow ? YELLOW : "#fff";
  return (
    <div style={{ position: "absolute", left: 36, top: 470, opacity: o, fontFamily: FONT }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "8px 22px 10px", borderRadius: 18,
        background: "rgba(10,12,16,0.62)", border: "2px solid rgba(255,255,255,0.22)", color: col, fontWeight: 900, fontSize: 36 }}>
        <span style={{ fontSize: 26 }}>{sp.freeze ? "❚❚" : "▶"}</span>{text}
      </div>
    </div>
  );
};

// 点を指すラベル
const Labels: React.FC<{ t: number; frame: number }> = ({ t, frame }) => (
  <>
    {(edit.labels as { from: number; to: number; pt: string; text: string; side: string }[]).map((l, i) => {
      if (t < l.from || t > l.to) return null;
      const o = fade(t, l.from, l.to, 0.2);
      const gap = 70;
      const left = l.side === "left";
      const [x, y] = pt(l.pt, frame);
      return (
        <div key={i} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }}>
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            <line x1={left ? x - gap : x + gap} y1={y} x2={left ? x - 10 : x + 10} y2={y} stroke="#fff" strokeWidth={5} strokeLinecap="round" />
            <polygon points={left ? `${x - 4},${y} ${x - 22},${y - 11} ${x - 22},${y + 11}` : `${x + 4},${y} ${x + 22},${y - 11} ${x + 22},${y + 11}`} fill="#fff" />
          </svg>
          <div style={{ position: "absolute", top: y - 34, ...(left ? { right: W - (x - gap) + 8 } : { left: x + gap + 8 }), whiteSpace: "nowrap",
            padding: "6px 20px 8px", borderRadius: 16, background: "rgba(10,12,16,0.72)", color: "#fff", fontFamily: FONT, fontWeight: 900,
            fontSize: 40, boxShadow: "0 4px 16px rgba(0,0,0,0.35)" }}>
            {l.text}
          </div>
        </div>
      );
    })}
  </>
);

// なぜ同じ速さ？ 引っぱる力（赤い矢印）と動かしにくさ（青）
const Forces: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const { from, to } = edit.forces;
  if (t < from || t > to) return null;
  const o = fade(t, from, to, 0.25);
  const grow = (a: number, d = 0.7) => interpolate(t, [a, a + d], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const [bx, by] = pt("vball", frame);
  const [bxr] = pt("vballR", frame);
  const [fx, fy] = pt("vfeather", frame);
  const [fxl] = pt("vfeatherL", frame);
  const cbx = (bx + bxr) / 2, cfx = (fx + fxl) / 2 - 8;
  const gB = grow(35.3, 0.9), gF = grow(36.4), gM = grow(41.7), gR = grow(45.1, 0.5);
  const arrow = (x: number, y: number, L: number, g: number, w: number) => {
    if (g <= 0) return null;
    const y2 = y + L * g;
    const head = Math.min(30, L * 0.45);
    return (
      <g>
        <line x1={x} y1={y} x2={x} y2={y2 - head * 0.6} stroke={RED} strokeWidth={w} strokeLinecap="round" />
        <polygon points={`${x},${y2 + 4} ${x - head * 0.75},${y2 - head} ${x + head * 0.75},${y2 - head}`} fill={RED} />
      </g>
    );
  };
  const chip = (x: number, y: number, label: string, value: string, col: string, g: number, align: "left" | "right") => (
    <div style={{ position: "absolute", top: y, ...(align === "left" ? { right: W - x } : { left: x }), opacity: g,
      transform: `translateY(${(1 - g) * 12}px)`, whiteSpace: "nowrap", fontFamily: FONT, textAlign: align === "left" ? "right" : "left" }}>
      <div style={{ display: "inline-block", padding: "6px 18px 8px", borderRadius: 14, background: "rgba(10,12,16,0.74)", border: `3px solid ${col}` }}>
        <div style={{ fontSize: 28, fontWeight: 700, color: col }}>{label}</div>
        <div style={{ fontSize: 50, fontWeight: 900, color: "#fff", lineHeight: 1.05, fontVariantNumeric: "tabular-nums" }}>{value}</div>
      </div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}>
        {arrow(cbx, by + 34, 330, gB, 16)}
        {arrow(cfx, fy + 18, 34, gF, 8)}
      </svg>
      {chip(cbx - 40, by - 190, "引っぱる力", "2600", RED, gB, "left")}
      {chip(cfx + 30, fy - 190, "引っぱる力", "1", RED, gF, "right")}
      {chip(cbx - 40, by - 70, "動かしにくさ", "2600", BLUE, gM, "left")}
      {chip(cfx + 30, fy - 70, "動かしにくさ", "1", BLUE, gM, "right")}
      <div style={{ position: "absolute", left: 60, right: 60, top: 1390, opacity: gR, transform: `scale(${0.92 + 0.08 * gR})`, textAlign: "center",
        fontFamily: FONT, padding: "18px 20px 22px", borderRadius: 28, background: "rgba(10,12,16,0.78)", border: `3px solid ${YELLOW}` }}>
        <div style={{ fontSize: 40, fontWeight: 700, color: "#fff" }}>
          <span style={{ color: RED }}>引っぱる力</span> ÷ <span style={{ color: BLUE }}>動かしにくさ</span>
        </div>
        <div style={{ fontSize: 58, fontWeight: 900, color: YELLOW, marginTop: 4 }}>どちらも同じ → 同じ速さ</div>
      </div>
    </div>
  );
};

export const VacuumShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.3) 100%)" }} />
      <Tags t={t} frame={frame} />
      <Forces t={t} frame={frame} />
      <Labels t={t} frame={frame} />
      <Gauge t={t} />
      <Speed t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
