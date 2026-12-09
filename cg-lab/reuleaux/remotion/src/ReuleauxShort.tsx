import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import overlay from "../../data/overlay.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.7), 0 2px 6px rgba(0,0,0,0.55), 0 4px 22px rgba(0,0,0,0.45)";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ORANGE = "#ff8a3d", CYAN = "#5fd8ff", GOLD = "#ffd27a", RED = "#ff4b3a", BLUE = "#4f9dff";
const PANEL: React.CSSProperties = { background: "rgba(6,8,12,0.66)", border: "2px solid rgba(255,255,255,0.16)", borderRadius: 30 };

type Fr = { board: number; c: number[]; dist_c: number; dist_r: number; cal_deg: number };
const FR = overlay.frames as Fr[];
const at = (frame: number) => FR[Math.max(0, Math.min(frame, FR.length - 1))];
const shot = (id: string) => edit.shots.find((s) => s.id === id)!;

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id] ?? 2.5;
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.45, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.25) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));
const pop = (t: number, a: number) => interpolate(t, [a, a + 0.18, a + 0.3], [0.6, 1.08, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const prog = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });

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

// ---------------------------------------------------------------- B: 高さのグラフ（同じ目盛りで、板はまっすぐ・コロの中心は波打つ）
const HeightGraph: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = shot("B_side");
  const a = s.t0 + 0.3, b = s.t1;
  if (t < a - 0.1 || t > b) return null;
  const o = fade(t, a, b, 0.35);
  const WW = 760, HH = 150, CM = 2.2;           // 1 段 = 2.2cm の幅（どちらの段も同じ目盛り）
  const f0 = Math.round(a * edit.fps), f1 = Math.round(b * edit.fps);
  const row = (val: (f: Fr) => number, mid: number, col: string) => {
    const pts: string[] = [];
    for (let f = f0; f <= Math.min(frame, f1); f++) {
      const x = ((f - f0) / (f1 - f0)) * WW;
      const y = HH / 2 - ((val(at(f)) - mid) / CM) * HH;
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return <polyline points={pts.join(" ")} fill="none" stroke={col} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" />;
  };
  const cur = at(frame);
  const label = (title: string, v: number, col: string) => (
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", width: WW, marginBottom: 4 }}>
      <div style={{ fontSize: 34, fontWeight: 900, color: col }}>{title}</div>
      <div style={{ fontSize: 40, fontWeight: 900, fontVariantNumeric: "tabular-nums" }}>{v.toFixed(1)}<span style={{ fontSize: 26, marginLeft: 6 }}>cm</span></div>
    </div>
  );
  const grid = (
    <g>{[0.25, 0.5, 0.75].map((k) => <line key={k} x1={0} x2={WW} y1={HH * k} y2={HH * k} stroke="rgba(255,255,255,0.12)" strokeWidth={2} />)}</g>
  );
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1130, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ ...PANEL, padding: "22px 40px 26px", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
        {label("板の高さ", cur.board, GOLD)}
        <svg width={WW} height={HH}>{grid}{row((f) => f.board, 10.0, GOLD)}</svg>
        <div style={{ height: 14 }} />
        {label("コロの中心の高さ", cur.c[1], RED)}
        <svg width={WW} height={HH}>{grid}{row((f) => f.c[1], 5.0, RED)}</svg>
        <div style={{ fontSize: 24, fontWeight: 700, opacity: 0.7, marginTop: 8 }}>※ 2 つのグラフは同じ目盛り（1 段の高さ 2.2cm）</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- C: はばの寸法線
const WidthDim: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = shot("C_width");
  const a = s.t0 + 0.6, b = s.t1;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const [y0, y1] = overlay.caliper.ruler;
  const x = 960;
  const d = at(frame);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <defs>
          <marker id="ah" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto-start-reverse">
            <path d="M0,0 L8,4 L0,8 z" fill={GOLD} />
          </marker>
        </defs>
        <line x1={x} x2={x} y1={y0 + 6} y2={y1 - 6} stroke={GOLD} strokeWidth={6} markerStart="url(#ah)" markerEnd="url(#ah)" />
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: y1 + 150, display: "flex", justifyContent: "center" }}>
        <div style={{ ...PANEL, padding: "16px 40px 20px", display: "flex", gap: 40, fontFamily: FONT, color: "#fff", textShadow: SHADOW, alignItems: "baseline" }}>
          <div style={{ fontSize: 40, fontWeight: 900 }}>
            <span style={{ fontSize: 30, opacity: 0.8, marginRight: 12 }}>回した角度</span>
            <span style={{ fontVariantNumeric: "tabular-nums" }}>{Math.round(d.cal_deg)}°</span>
          </div>
          <div style={{ fontSize: 40, fontWeight: 900, color: GOLD }}>
            <span style={{ fontSize: 30, opacity: 0.85, marginRight: 12 }}>はば</span>{overlay.W_cm.toFixed(1)} cm
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- D: 作図（正三角形 → コンパスで3本の弧）と名前
const arcPath = (cx: number, cy: number, r: number, a0: number, a1: number) => {
  const p = (a: number) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
  const [x0, y0] = p(a0), [x1, y1] = p(a1);
  return `M${x0.toFixed(1)},${y0.toFixed(1)} A${r},${r} 0 0 1 ${x1.toFixed(1)},${y1.toFixed(1)}`;
};
const Build: React.FC<{ t: number }> = ({ t }) => {
  const s = shot("D_build");
  if (t < s.t0 || t > s.t1) return null;
  const o = fade(t, s.t0, s.t1, 0.3);
  const V = overlay.build.verts as number[][];
  const r = overlay.build.r;
  const T0 = s.t0 + 0.6;
  const tri = prog(t, T0 + 0.5, T0 + 1.6);
  const triLen = 3 * r;
  // 弧 k: 頂点 k を中心に、頂点 k+1 → k+2（画面は y が下向きなので、角度は時計回りに増える）
  const arcs = [0, 1, 2].map((k) => {
    const c = V[k], p1 = V[(k + 1) % 3], p2 = V[(k + 2) % 3];
    let a1 = Math.atan2(p1[1] - c[1], p1[0] - c[0]);
    let a2 = Math.atan2(p2[1] - c[1], p2[0] - c[0]);
    if (Math.sin(a2 - a1) < 0) [a1, a2] = [a2, a1];
    if (a2 < a1) a2 += 2 * Math.PI;
    const ta = T0 + 2.0 + k * 1.15;
    const u = prog(t, ta, ta + 0.95);
    const ext = 0.10;   // 少し長めに描いて、交わるところを見せる
    const from = a1 - ext, to = a1 - ext + (a2 - a1 + 2 * ext) * u;
    const pen = [c[0] + r * Math.cos(to), c[1] + r * Math.sin(to)];
    const showC = t > ta - 0.15 && t < ta + 1.15;
    return { c, from, to, u, pen, showC, k };
  });
  const filled = interpolate(t, [T0 + 5.6, T0 + 6.2], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <polygon points={V.map((v) => v.join(",")).join(" ")} fill="none" stroke={CYAN} strokeWidth={5}
          strokeDasharray={triLen} strokeDashoffset={triLen * (1 - tri)} opacity={1 - 0.55 * filled} />
        {arcs.map((A) => A.u > 0 && (
          <path key={A.k} d={arcPath(A.c[0], A.c[1], r, A.from, A.to)} fill="none" stroke={GOLD} strokeWidth={7} strokeLinecap="round" />
        ))}
        {arcs.map((A) => A.showC && (
          <g key={"c" + A.k} opacity={fade(t, T0 + 1.85 + A.k * 1.15, T0 + 3.1 + A.k * 1.15, 0.15)}>
            <line x1={A.c[0]} y1={A.c[1]} x2={A.pen[0]} y2={A.pen[1]} stroke="rgba(255,255,255,0.85)" strokeWidth={4} strokeDasharray="14 10" />
            <circle cx={A.c[0]} cy={A.c[1]} r={14} fill="none" stroke="#fff" strokeWidth={4} />
            <circle cx={A.pen[0]} cy={A.pen[1]} r={10} fill={GOLD} />
          </g>
        ))}
        {V.map((v, i) => (
          <circle key={i} cx={v[0]} cy={v[1]} r={11 * interpolate(t, [T0 + i * 0.15, T0 + 0.25 + i * 0.15], [0, 1], clamp)} fill={CYAN} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

const NameCard: React.FC<{ t: number }> = ({ t }) => {
  const a = 28.5, b = shot("D_build").t1 - 0.05;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.35);
  const sc = interpolate(t, [a, a + 0.5], [0.9, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1300, textAlign: "center", opacity: o, fontFamily: FONT,
      textShadow: SHADOW, transform: `scale(${sc})` }}>
      <div style={{ display: "inline-block", padding: "18px 50px 24px", borderRadius: 26, background: "rgba(6,8,12,0.66)", border: `2px solid ${GOLD}66` }}>
        <div style={{ fontSize: 96, fontWeight: 900, color: GOLD, letterSpacing: "0.04em", lineHeight: 1.15 }}>ルーローの三角形</div>
        <div style={{ fontSize: 38, fontWeight: 900, color: "#fff", marginTop: 8 }}>はばがどこも同じ形（定幅図形）</div>
        <div style={{ fontSize: 28, fontWeight: 700, color: "#fff", opacity: 0.8, marginTop: 8 }}>
          名前は、ドイツの機械工学者 F. ルーロー（1829–1905）から
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- E: 進んだ距離のバー
const Race: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const s = shot("E_race");
  const a = s.t0 + 0.5, b = s.t1;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.35);
  const d = at(frame);
  const P = overlay.perimeter_cm;
  const BW = 560;
  const done = t > edit.race.roll[1] + 0.1;
  const bar = (name: string, col: string, v: number) => (
    <div style={{ display: "flex", alignItems: "center", gap: 20, marginTop: 14 }}>
      <div style={{ width: 230, fontSize: 34, fontWeight: 900, color: col, textAlign: "right" }}>{name}</div>
      <div style={{ position: "relative", width: BW, height: 30, background: "rgba(255,255,255,0.10)", borderRadius: 15 }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: (BW * Math.max(0, v)) / (P * 1.08), background: col, borderRadius: 15 }} />
        <div style={{ position: "absolute", left: (BW * P) / (P * 1.08) - 2, top: -8, bottom: -8, width: 4, background: GOLD }} />
      </div>
      <div style={{ width: 170, fontSize: 40, fontWeight: 900, fontVariantNumeric: "tabular-nums" }}>{Math.max(0, v).toFixed(1)}<span style={{ fontSize: 24, marginLeft: 6 }}>cm</span></div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1330, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ ...PANEL, padding: "16px 36px 26px", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
        <div style={{ fontSize: 28, fontWeight: 700, opacity: 0.8 }}>1回転で進んだ距離（はばはどちらも {overlay.W_cm.toFixed(0)}cm）</div>
        {bar("円", BLUE, d.dist_c)}
        {bar("ルーロー", ORANGE, d.dist_r)}
        {done && (
          <div style={{ marginTop: 18, textAlign: "center", fontSize: 40, fontWeight: 900, color: GOLD, transform: `scale(${pop(t, edit.race.roll[1] + 0.1)})` }}>
            {t < 42.4 ? "どちらも 31.4cm" : "まわりの長さ ＝ 3.14 × はば"}
          </div>
        )}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- 説明の札
const Chip: React.FC<{ t: number; a: number; b: number; children: React.ReactNode; top?: number; size?: number }> =
  ({ t, a, b, children, top = 1440, size = 36 }) => {
    if (t < a || t > b) return null;
    return (
      <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", opacity: fade(t, a, b, 0.3) }}>
        <div style={{ display: "inline-block", padding: "12px 34px 16px", borderRadius: 30, background: "rgba(6,8,12,0.66)",
          border: "2px solid rgba(255,255,255,0.18)", color: "#fff", fontFamily: FONT, fontWeight: 700, fontSize: size, lineHeight: 1.45,
          textShadow: SHADOW, transform: `scale(${pop(t, a)})` }}>{children}</div>
      </div>
    );
  };

export const ReuleauxShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const black = Math.max(interpolate(t, [0, 0.5], [1, 0], clamp), interpolate(t, [edit.duration - 0.8, edit.duration], [0, 1], clamp));
  const F = shot("F_drill");
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 26%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.45) 100%)" }} />
      <HeightGraph t={t} frame={frame} />
      <WidthDim t={t} frame={frame} />
      <Build t={t} />
      <NameCard t={t} />
      <Race t={t} frame={frame} />
      <Chip t={t} a={F.t0 + 1.4} b={F.t0 + 4.8}>白い線 ＝ 角の 1 つにつけたペンの跡</Chip>
      <Chip t={t} a={51.2} b={F.t1 - 0.1} size={34}>
        <span style={{ color: GOLD, fontWeight: 900 }}>四角い穴をあけるドリル</span>（約100年前に発明）<br />
        正方形の約 98.8% をけずれる（角だけ少し丸く残る）
      </Chip>
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: black }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
