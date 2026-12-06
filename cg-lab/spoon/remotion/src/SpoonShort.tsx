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
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd23f";
const CYAN = "#4ec3ff";
const RED = "#ff5a4e";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Shot = { id: string; start: number; end: number; pov: boolean };
const SHOTS = edit.shots as Shot[];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.start && t < s.end) ?? SHOTS[SHOTS.length - 1];

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.2) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));
const ease = (t: number, a: number, d: number) => interpolate(t, [a, a + d], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });

// ---------------------------------------------------------------- テロップ
const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: 220, left: 40, right: 40, textAlign: "center", fontFamily: FONT,
      fontWeight: 700, fontSize: 60, lineHeight: 1.38, letterSpacing: "0.02em", color: "#fff", whiteSpace: "pre-line",
      opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

// ---------------------------------------------------------------- 「人形の目線」バッジと距離
const EyeIcon: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size * 0.62} viewBox="0 0 50 31" style={{ marginRight: 12, verticalAlign: "middle" }}>
    <path d="M2 15.5 C 12 2, 38 2, 48 15.5 C 38 29, 12 29, 2 15.5 Z" fill="none" stroke="#fff" strokeWidth={3.2} />
    <circle cx={25} cy={15.5} r={7.5} fill="#fff" />
  </svg>
);

const PovBadge: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = shotAt(t);
  if (!s.pov) return null;
  const o = fade(t, s.start, s.end, 0.25);
  const dist = (timeline.dist as number[])[Math.min(frame, timeline.dist.length - 1)];
  const showDist = s.id === "F_near";
  const dO = showDist ? fade(t, 41.0, s.end - 0.3, 0.4) : 0;
  return (
    <div style={{ position: "absolute", left: 44, top: 70, opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW,
      display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
      <div style={{ display: "inline-flex", alignItems: "center", padding: "10px 26px 12px 20px", borderRadius: 40,
        background: "rgba(10,12,16,0.55)", border: "2px solid rgba(255,255,255,0.25)", fontSize: 34, fontWeight: 700 }}>
        <EyeIcon size={46} />人形の目線
      </div>
      {showDist && (
        <div style={{ position: "fixed", right: 44, top: 70, textAlign: "right", opacity: dO, display: "inline-block", padding: "8px 24px 10px", borderRadius: 26,
          background: "rgba(10,12,16,0.55)", border: "2px solid rgba(255,255,255,0.18)" }}>
          <div style={{ fontSize: 26, fontWeight: 700, opacity: 0.85 }}>目とスプーンの距離</div>
          <div style={{ fontSize: 64, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.05, color: YELLOW }}>
            {dist.toFixed(1)}<span style={{ fontSize: 36, marginLeft: 6 }}>cm</span>
          </div>
        </div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------- ポンと出る大きな文字
const Tags: React.FC<{ t: number }> = ({ t }) => (
  <>
    {(edit.tags as { from: number; to: number; text: string; color: string }[]).map((g, i) => {
      if (t < g.from || t > g.to) return null;
      const o = fade(t, g.from, g.to, 0.15);
      const k = t - g.from;
      const s = k < 0.35 ? interpolate(k, [0, 0.18, 0.35], [0.3, 1.15, 1.0], clamp) : 1 + 0.015 * Math.sin(k * 5);
      const long = g.text.length > 6;
      return (
        <div key={i} style={{ position: "absolute", left: 0, right: 0, top: long ? 1530 : 1480, textAlign: "center", opacity: o }}>
          <span style={{ display: "inline-block", transform: `scale(${s}) rotate(${long ? 0 : -4}deg)`, fontFamily: FONT, fontWeight: 900,
            fontSize: long ? 84 : 132, color: g.color, WebkitTextStroke: "10px white", paintOrder: "stroke fill",
            filter: "drop-shadow(0 6px 18px rgba(0,0,0,0.45))", letterSpacing: "0.03em" }}>
            {g.text}
          </span>
        </div>
      );
    })}
  </>
);

// ---------------------------------------------------------------- 図: 人形の顔のアイコン
const Face: React.FC<{ x: number; y: number; s: number; flip?: boolean; ghost?: boolean; dashed?: boolean }> = ({ x, y, s, flip, ghost, dashed }) => {
  const st = dashed ? { strokeDasharray: "8 7" } : {};
  return (
    <g transform={`translate(${x} ${y}) scale(${s}) ${flip ? "rotate(180)" : ""}`} opacity={ghost ? 0.85 : 1}>
      {dashed ? (
        <>
          <circle cx={0} cy={0} r={78} fill="rgba(255,255,255,0.06)" stroke="#fff" strokeWidth={4 / s} {...st} />
          <path d="M -86 -22 C -86 -95, 86 -95, 86 -22 Z" fill="rgba(201,122,16,0.25)" stroke="#fff" strokeWidth={4 / s} {...st} />
          <circle cx={0} cy={-104} r={20} fill="rgba(241,233,216,0.2)" stroke="#fff" strokeWidth={4 / s} {...st} />
          <circle cx={-27} cy={8} r={8} fill="#fff" /><circle cx={27} cy={8} r={8} fill="#fff" />
          <path d="M -16 40 Q 0 52 16 40" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" />
        </>
      ) : (
        <>
          <circle cx={0} cy={0} r={78} fill="#dcb88d" />
          <path d="M -78 0 A 78 78 0 0 1 -62 -47 L -62 30 Z" fill="#2a1a12" />
          <path d="M 78 0 A 78 78 0 0 0 62 -47 L 62 30 Z" fill="#2a1a12" />
          <path d="M -86 -22 C -86 -95, 86 -95, 86 -22 Z" fill="#c97a10" />
          <rect x={-90} y={-38} width={180} height={26} rx={13} fill="#b56a0a" />
          <circle cx={0} cy={-104} r={20} fill="#f1e9d8" />
          <ellipse cx={-27} cy={8} rx={8} ry={12} fill="#1a1214" /><ellipse cx={27} cy={8} rx={8} ry={12} fill="#1a1214" />
          <circle cx={-29} cy={3} r={2.6} fill="#fff" /><circle cx={25} cy={3} r={2.6} fill="#fff" />
          <ellipse cx={-48} cy={30} rx={14} ry={9} fill="#f08a8a" opacity={0.7} />
          <ellipse cx={48} cy={30} rx={14} ry={9} fill="#f08a8a" opacity={0.7} />
          <path d="M -16 42 Q 0 54 16 42" stroke="#9e2a1e" strokeWidth={5} fill="none" strokeLinecap="round" />
        </>
      )}
    </g>
  );
};

// 線を引いていく（0→1）
const Ray: React.FC<{ pts: number[][]; p: number; color: string; dashed?: boolean; width?: number; arrow?: boolean; o?: number }> = ({ pts, p, color, dashed, width = 7, arrow = true, o = 1 }) => {
  if (p <= 0) return null;
  const seg = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let left = total * p;
  const out: number[][] = [pts[0]];
  for (let i = 0; i < seg.length && left > 0; i++) {
    const u = Math.min(1, left / seg[i]);
    out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u]);
    left -= seg[i];
  }
  const d = out.map((q, i) => `${i ? "L" : "M"} ${q[0]} ${q[1]}`).join(" ");
  const a = out[out.length - 1], b = out[out.length - 2] ?? pts[0];
  const ang = Math.atan2(a[1] - b[1], a[0] - b[0]);
  return (
    <g opacity={o}>
      {!dashed && <path d={d} stroke={color} strokeWidth={width * 3.2} fill="none" opacity={0.22} strokeLinecap="round" strokeLinejoin="round" />}
      <path d={d} stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={dashed ? "14 12" : undefined} />
      {arrow && !dashed && p > 0.05 && (
        <polygon points="0,0 -26,-13 -26,13" fill={color} transform={`translate(${a[0]} ${a[1]}) rotate(${(ang * 180) / Math.PI})`} />
      )}
    </g>
  );
};

// ---------------------------------------------------------------- 図: へこんだ鏡・ふくらんだ鏡・近づいたとき
const PW = 1000, PH = 700;
const AX = 360;          // 光軸の高さ
let MX = 820;            // 鏡の頂点（図の種類で変える）
const RC = 460, FC = RC / 2;
const HT = 112, HC = 80; // 顔のてっぺん（帽子のぼんぼり）とあご

const mirrorX = (y: number, convex: boolean) => {
  const dy = y - AX;
  const sag = RC - Math.sqrt(RC * RC - dy * dy);
  return convex ? MX + sag : MX - sag;
};
const mirrorPath = (convex: boolean) => {
  const pts: string[] = [];
  for (let y = AX - 270; y <= AX + 270; y += 10) pts.push(`${pts.length ? "L" : "M"} ${mirrorX(y, convex)} ${y}`);
  return pts.join(" ");
};
const lineAt = (p: number[], q: number[], x: number) => [x, p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0])];

const Mirror: React.FC<{ convex: boolean; label: string }> = ({ convex, label }) => (
  <g>
    <path d={mirrorPath(convex)} stroke="#e9eef5" strokeWidth={12} fill="none" strokeLinecap="round" />
    {/* 裏側のハッチ */}
    {Array.from({ length: 19 }, (_, i) => {
      const y = AX - 255 + i * 28;
      const x = mirrorX(y, convex) + 8;
      return <line key={i} x1={x} y1={y} x2={x + 22} y2={y + 18} stroke="rgba(233,238,245,0.55)" strokeWidth={4} />;
    })}
    <text x={MX + 18} y={AX - 300} fill="#fff" fontSize={36} fontWeight={700} textAnchor="end" fontFamily={FONT}>{label}</text>
  </g>
);

const Diagram: React.FC<{ t: number }> = ({ t }) => {
  const dg = (edit.diagrams as { from: number; to: number; kind: string; steps: number[] }[]).find((d) => t >= d.from - 0.05 && t < d.to + 0.05);
  if (!dg) return null;
  const o = fade(t, dg.from, dg.to, 0.35);
  const rise = interpolate(t - dg.from, [0, 0.45], [40, 0], { ...clamp, easing: Easing.out(Easing.cubic) });
  const k = dg.kind;
  const convex = k === "convex";
  MX = convex ? 690 : 820;
  const near = k === "near";
  const OX = near ? MX - 200 : 190;                 // 顔の位置
  const sFace = near ? 0.8 : 0.85;
  const top = [OX, AX - HT * sFace], chin = [OX, AX + HC * sFace];
  const base = ease(t, dg.from + 0.15, 0.5);
  const st = dg.steps;
  const F = [MX - FC, AX];
  const Fv = [MX + FC, AX];

  let content: React.ReactNode = null;
  if (!convex) {
    const mt = [mirrorX(top[1], false), top[1]], mc = [mirrorX(chin[1], false), chin[1]];
    const d = MX - OX;
    if (!near) {
      const di = (FC * d) / (d - FC);
      const xi = MX - di;
      const it = lineAt(mt, F, xi), ic = lineAt(mc, F, xi);
      const pTop = ease(t, st[0] + 0.1, 1.3), pChin = ease(t, st[1] + 0.1, 1.3), pX = ease(t, st[2] + 0.2, 0.5);
      const endT = lineAt(mt, F, 80), endC = lineAt(mc, F, 80);
      const pulse = 1 + 0.12 * Math.sin((t - st[2]) * 7);
      const scale = (it[1] - ic[1]) / ((HT + HC) * sFace / sFace) ;
      content = (
        <>
          <Ray pts={[top, mt, endT]} p={pTop} color={YELLOW} />
          <Ray pts={[chin, mc, endC]} p={pChin} color={CYAN} />
          {pX > 0 && (
            <g opacity={pX}>
              <circle cx={F[0]} cy={F[1]} r={30 * pulse} fill="none" stroke="#fff" strokeWidth={5} />
              <text x={F[0]} y={F[1] - 48} fill="#fff" fontSize={34} fontWeight={700} textAnchor="middle" fontFamily={FONT}>交差</text>
              <Face x={xi} y={(it[1] + ic[1]) / 2 + 6} s={Math.abs(scale) * 0.85} flip ghost />
              <text x={xi} y={it[1] + 70} fill={RED} fontSize={44} fontWeight={900} textAnchor="middle" fontFamily={FONT}
                stroke="#fff" strokeWidth={8} paintOrder="stroke">逆さま</text>
            </g>
          )}
        </>
      );
    } else {
      // 近いとき: 鏡ではね返った光は、交差する前に目に届く
      const pR = ease(t, st[0] + 0.1, 1.2);
      const eyeT = lineAt(mt, F, OX), eyeC = lineAt(mc, F, OX);
      const lbl = ease(t, st[0] + 1.4, 0.5);
      content = (
        <>
          <Ray pts={[top, mt, eyeT]} p={pR} color={YELLOW} />
          <Ray pts={[chin, mc, eyeC]} p={pR} color={CYAN} />
          <g opacity={lbl * 0.75}>
            <Ray pts={[eyeT, F]} p={1} color={YELLOW} dashed width={4} />
            <Ray pts={[eyeC, F]} p={1} color={CYAN} dashed width={4} />
            <circle cx={F[0]} cy={F[1]} r={20} fill="none" stroke="rgba(255,255,255,0.7)" strokeWidth={4} strokeDasharray="6 6" />
          </g>
          <g opacity={lbl}>
            <text x={470} y={AX + 250} fill="#fff" fontSize={44} fontWeight={900} textAnchor="middle" fontFamily={FONT}
              stroke="rgba(0,0,0,0.5)" strokeWidth={6} paintOrder="stroke">交差する前に目に届く</text>
          </g>
        </>
      );
    }
  } else {
    const mt = [mirrorX(top[1], true), top[1]], mc = [mirrorX(chin[1], true), chin[1]];
    const dirT = [mt[0] - Fv[0], mt[1] - Fv[1]], dirC = [mc[0] - Fv[0], mc[1] - Fv[1]];
    const far = (m: number[], dir: number[]) => {
      const u = (m[0] - 60) / -dir[0];
      return [m[0] + dir[0] * u, m[1] + dir[1] * u];
    };
    const pR = ease(t, st[0] + 0.05, 1.3);
    const pV = ease(t, st[0] + 2.2, 0.6);
    const d = MX - OX;
    const di = (FC * d) / (d + FC);
    const xi = MX + di;
    const it = lineAt(mt, Fv, xi), ic = lineAt(mc, Fv, xi);
    const scale = (ic[1] - it[1]) / (HT + HC);
    content = (
      <>
        <Ray pts={[top, mt, far(mt, dirT)]} p={pR} color={YELLOW} />
        <Ray pts={[chin, mc, far(mc, dirC)]} p={pR} color={CYAN} />
        <g opacity={pV}>
          <Ray pts={[mt, Fv]} p={1} color={YELLOW} dashed width={4} />
          <Ray pts={[mc, Fv]} p={1} color={CYAN} dashed width={4} />
          <Face x={xi} y={(it[1] + ic[1]) / 2 + 4} s={scale * 0.95} dashed />
          <text x={xi - 10} y={ic[1] + 64} fill={CYAN} fontSize={40} fontWeight={900} textAnchor="middle" fontFamily={FONT}
            stroke="#fff" strokeWidth={8} paintOrder="stroke">そのまま</text>
        </g>
      </>
    );
  }
  return (
    <div style={{ position: "absolute", left: 30, top: 1050, width: 1020, height: 740, opacity: o, transform: `translateY(${rise}px)` }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 40, background: "rgba(14,18,26,0.78)", border: "2px solid rgba(255,255,255,0.16)",
        boxShadow: "0 18px 50px rgba(0,0,0,0.45)" }} />
      <svg viewBox={`0 0 ${PW} ${PH}`} width={1000} height={700} style={{ position: "absolute", left: 10, top: 20 }}>
        <g opacity={base}>
          <line x1={40} y1={AX} x2={960} y2={AX} stroke="rgba(255,255,255,0.22)" strokeWidth={3} strokeDasharray="10 10" />
          <Mirror convex={convex} label={convex ? "ふくらんだ鏡（裏側）" : "へこんだ鏡（内側）"} />
          <Face x={OX} y={AX} s={sFace} />
          {!near && (
            <g fontFamily={FONT} fontSize={28} fontWeight={700}>
              <text x={OX + 30} y={AX - HT * sFace - 22} fill={YELLOW}>てっぺん</text>
              <text x={OX + 30} y={AX + HC * sFace + 44} fill={CYAN}>あご</text>
            </g>
          )}
        </g>
        {content}
      </svg>
    </div>
  );
};

// ---------------------------------------------------------------- 全体
export const SpoonShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.7, edit.duration], [0, 1], clamp);
  const startFade = interpolate(t, [0, 0.3], [1, 0], clamp);
  const dg = (edit.diagrams as { from: number; to: number }[]).find((d) => t >= d.from - 0.4 && t < d.to + 0.4);
  const dim = dg ? fade(t, dg.from - 0.3, dg.to + 0.3, 0.5) : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 24%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.3) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 62%, rgba(0,0,0,0.6) 100%)", opacity: dim }} />
      <Diagram t={t} />
      <Tags t={t} />
      <PovBadge t={t} frame={frame} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: Math.max(endFade, startFade) }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
