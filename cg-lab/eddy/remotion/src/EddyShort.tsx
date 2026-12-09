import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import ann from "../../data/annotations.json";
import sim from "../../data/sim.json";

const FONT = "'Noto Sans JP', sans-serif";
const W = 1080, H = 1920;
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd21f";
const RED = "#ff5a4f";
const BLUE = "#4fb3ff";
const ORANGE = "#ff8a3d";
const GREEN = "#5ee36a";
const COPPER = "#f0a070";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = { ...clamp, easing: Easing.out(Easing.cubic) };
const A = ann as unknown as Record<string, number[][]>;

type Shot = { id: string; start: number; end: number; still?: number };
const SHOTS = edit.shots as Shot[];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.start && t < s.end) ?? SHOTS[SHOTS.length - 1];

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.5, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.25) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));
const pt = (key: string, frame: number) => {
  const a = A[key];
  const p = a[Math.min(frame, a.length - 1)];
  return [p[0] * W, p[1] * H];
};

const Panel: React.FC<{ style?: React.CSSProperties; children: React.ReactNode; border?: string }> = ({ style, children, border }) => (
  <div style={{ position: "absolute", padding: "18px 26px 22px", borderRadius: 28, background: "rgba(8,9,12,0.8)",
    border: `2px solid ${border ?? "rgba(255,255,255,0.18)"}`, fontFamily: FONT, color: "#fff", boxShadow: "0 10px 40px rgba(0,0,0,0.45)", ...style }}>
    {children}
  </div>
);

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: "10%", left: 36, right: 36, textAlign: "center", fontFamily: FONT,
      fontWeight: 700, fontSize: 56, lineHeight: 1.4, letterSpacing: "0.02em", color: "#fff",
      whiteSpace: "pre-line", opacity: o, transform: `translateY(${rise}px)`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

const Stopwatch: React.FC<{ t: number; t0: number; stop: number; label: string; style: React.CSSProperties; o: number; col?: string }> = ({ t, t0, stop, label, style, o, col }) => {
  const el = Math.max(0, Math.min(t - t0, stop));
  const done = t - t0 >= stop;
  return (
    <div style={{ position: "absolute", textAlign: "center", opacity: o, fontFamily: FONT, color: "#fff", textShadow: SHADOW, ...style }}>
      <div style={{ display: "inline-block", padding: "10px 24px 14px", borderRadius: 22, background: "rgba(8,9,12,0.7)", border: `2px solid ${done ? (col ?? YELLOW) : "rgba(255,255,255,0.22)"}` }}>
        <div style={{ fontSize: 28, fontWeight: 700 }}>{label}</div>
        <div style={{ fontSize: 76, fontWeight: 900, lineHeight: 1.05, fontVariantNumeric: "tabular-nums", color: done ? (col ?? YELLOW) : "#fff" }}>
          {el.toFixed(2)}<span style={{ fontSize: 38, marginLeft: 6 }}>秒</span>
        </div>
      </div>
    </div>
  );
};

// A: 銅のパイプに落としてからの時間
const HookTimer: React.FC<{ t: number }> = ({ t }) => {
  const a = 2.5, b = 10.9;
  if (t < a || t > b) return null;
  const st = (edit.shots[0].pipes as Record<string, (string | number)[]>).copper[1] as number;
  return <Stopwatch t={t} t0={st} stop={sim.copper.t_out} label="落としてから" style={{ left: 0, right: 0, top: 1420 }} o={fade(t, a, b)} />;
};

// B: 比べ
const Compare: React.FC<{ t: number }> = ({ t }) => {
  const a = 11.1, b = 16.35;
  if (t < a || t > b) return null;
  const o = fade(t, a, b);
  const g1 = interpolate(t, [a + 0.3, a + 0.9], [0, 1], ease);
  const g2 = interpolate(t, [a + 1.2, a + 3.2], [0, 1], ease);
  const maxW = 720;
  const row = (label: string, sec: number, col: string, g: number) => (
    <div style={{ marginTop: 18 }}>
      <div style={{ fontSize: 36, fontWeight: 700 }}>{label}</div>
      <div style={{ display: "flex", alignItems: "center", gap: 18, marginTop: 6 }}>
        <div style={{ height: 46, width: Math.max(8, (sec / 5) * maxW * g), borderRadius: 12, background: col }} />
        <div style={{ fontSize: 50, fontWeight: 900, color: col, opacity: g }}>{sec.toFixed(2)}秒</div>
      </div>
    </div>
  );
  return (
    <Panel style={{ left: 50, right: 50, top: 1220, opacity: o }}>
      <div style={{ fontSize: 34, fontWeight: 700, opacity: 0.9 }}>1mを通りぬける時間</div>
      {row("そのまま落とすと", 0.45, "#cfd6de", g1)}
      {row("銅のパイプの中", sim.copper.through, COPPER, g2)}
      <div style={{ textAlign: "right", fontSize: 54, fontWeight: 900, color: YELLOW, opacity: interpolate(t, [a + 3.3, a + 3.7], [0, 1], clamp) }}>約11倍 ゆっくり</div>
    </Panel>
  );
};

// C: 3本の競争（タイマーは画面下に3列。線でパイプの下の口とつなぐ）
const COLS = [200, 540, 880];
const Race: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const a = 16.5, b = 30.5;
  if (t < a || t > b) return null;
  const o = fade(t, a, b);
  const rel = 20.4;
  const items: [string, string, number, string][] = [["acrylic", "透明", sim.acrylic.t_out, "#dfe7ef"], ["alu", "アルミ", sim.alu.t_out, "#cfd6de"], ["copper", "銅", sim.copper.t_out, COPPER]];
  const top = 1540;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {items.map(([k, , , col], i) => {
          const [x, y] = pt(k + "_bot", frame);
          return <line key={k} x1={COLS[i]} y1={top} x2={x} y2={y + 8} stroke={col} strokeWidth={4} strokeDasharray="10 8" opacity={0.8} />;
        })}
      </svg>
      {items.map(([k, name, stop, col], i) => {
        const el = Math.max(0, Math.min(t - rel, stop));
        const done = t - rel >= stop;
        return (
          <div key={k} style={{ position: "absolute", left: COLS[i] - 150, width: 300, top, textAlign: "center", fontFamily: FONT, color: "#fff", textShadow: SHADOW }}>
            <div style={{ display: "inline-block", minWidth: 230, padding: "8px 16px 12px", borderRadius: 20, background: "rgba(8,9,12,0.8)", border: `3px solid ${done ? col : "rgba(255,255,255,0.2)"}` }}>
              <div style={{ fontSize: 36, fontWeight: 900, color: col }}>{name}</div>
              <div style={{ fontSize: 62, fontWeight: 900, fontVariantNumeric: "tabular-nums", color: done ? YELLOW : "#fff", lineHeight: 1.1 }}>
                {el.toFixed(1)}<span style={{ fontSize: 32 }}>秒</span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

// D: 磁石にくっつかない（同じ3列の位置に）
const Check: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const a = 30.7, b = 34.5;
  if (t < a || t > b) return null;
  const o = fade(t, a, b);
  const items: [string, string, number][] = [["alu", "アルミ", 1], ["copper", "銅", 2]];
  const top = 1520;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {items.map(([k, , i]) => {
          const [x, y] = pt(k + "_bot", frame);
          return <line key={k} x1={COLS[i]} y1={top} x2={x} y2={y + 8} stroke={RED} strokeWidth={4} strokeDasharray="10 8" opacity={0.8} />;
        })}
      </svg>
      {items.map(([k, name, i], j) => {
        const g = interpolate(t, [a + 0.6 + j * 0.4, a + 1.0 + j * 0.4], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.8)) });
        return (
          <div key={k} style={{ position: "absolute", left: COLS[i] - 160, width: 320, top, textAlign: "center", opacity: g, transform: `scale(${g})`, fontFamily: FONT, color: "#fff" }}>
            <div style={{ display: "inline-block", padding: "12px 20px", borderRadius: 22, background: "rgba(8,9,12,0.82)", border: `3px solid ${RED}` }}>
              <div style={{ fontSize: 36, fontWeight: 900 }}>{name}</div>
              <div style={{ fontSize: 30, fontWeight: 700 }}>🧲 磁石に</div>
              <div style={{ fontSize: 40, fontWeight: 900, color: RED }}>くっつかない</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

const Arrow: React.FC<{ x: number; y: number; dx: number; dy: number; len: number; col: string; w: number }> = ({ x, y, dx, dy, len, col, w }) => {
  const x2 = x + dx * len, y2 = y + dy * len;
  const head = w * 2.4;
  const nx = -dy, ny = dx;
  return (
    <g>
      <line x1={x} y1={y} x2={x2 - dx * head * 0.6} y2={y2 - dy * head * 0.6} stroke={col} strokeWidth={w} strokeLinecap="round" />
      <polygon points={`${x2 + dx * 4},${y2 + dy * 4} ${x2 - dx * head + nx * head * 0.7},${y2 - dy * head + ny * head * 0.7} ${x2 - dx * head - nx * head * 0.7},${y2 - dy * head - ny * head * 0.7}`} fill={col} />
    </g>
  );
};

const Tag: React.FC<{ x: number; y: number; text: string; col: string; g: number; anchor?: "left" | "right" | "center"; size?: number }> = ({ x, y, text, col, g, anchor = "center", size = 40 }) => (
  <div style={{ position: "absolute", top: y, left: x, opacity: g, transform: `translate(${anchor === "center" ? "-50%" : anchor === "right" ? "-100%" : "0"}, -50%)`,
    whiteSpace: "pre", textAlign: "center", padding: "6px 18px 8px", borderRadius: 14, background: "rgba(8,9,12,0.8)", border: `3px solid ${col}`,
    color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: size, lineHeight: 1.25 }}>
    {text}
  </div>
);

// E: 断面図の説明
const Inside: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const a = 34.7, b = 52.5;
  if (t < a || t > b) return null;
  const o = fade(t, a, b);
  const [mx, my] = pt("mag", frame);
  const [rx, ry] = pt("mag_r", frame);
  const [lx, ly] = pt("ring_lo", frame);
  const [hx, hy] = pt("ring_hi", frame);
  const gMag = interpolate(t, [35.2, 35.6], [0, 1], clamp);
  const gEddy = interpolate(t, [38.6, 39.0], [0, 1], clamp);
  const gForce = interpolate(t, [47.2, 47.7], [0, 1], ease);
  const gBrake = interpolate(t, [49.6, 50.1], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}>
        <g opacity={gMag}>
          <line x1={rx + 10} y1={ry} x2={rx + 120} y2={ry} stroke="#fff" strokeWidth={5} strokeLinecap="round" />
        </g>
        {gForce > 0 && (
          <g opacity={gForce}>
            <Arrow x={lx - 150} y={ly + 70} dx={0} dy={-1} len={140 * gForce} col={ORANGE} w={16} />
            <Arrow x={hx - 150} y={hy + 70} dx={0} dy={-1} len={140 * gForce} col={BLUE} w={16} />
          </g>
        )}
        {gBrake > 0 && <Arrow x={mx + 240} y={my + 120} dx={0} dy={-1} len={240 * gBrake} col={YELLOW} w={26} />}
      </svg>
      <Tag x={rx + 130} y={ry} text="磁石" col="#fff" g={gMag} anchor="left" />
      <Tag x={lx + 150} y={ly} text={"うず電流"} col={ORANGE} g={gEddy} anchor="left" size={36} />
      <Tag x={hx + 150} y={hy} text={"うず電流"} col={BLUE} g={gEddy} anchor="left" size={36} />
      <Tag x={lx - 150} y={ly + 120} text="押し返す" col={ORANGE} g={gForce} size={36} />
      <Tag x={hx - 150} y={hy + 120} text="引き止める" col={BLUE} g={gForce} size={36} />
      <Tag x={mx + 240} y={my + 170} text="ブレーキ" col={YELLOW} g={gBrake} size={44} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 1660, textAlign: "center", fontFamily: FONT, fontSize: 26, fontWeight: 700,
        color: "rgba(255,255,255,0.8)", textShadow: SHADOW, opacity: interpolate(t, [35.0, 35.5], [0, 1], clamp) }}>
        ※ パイプの手前半分を切って見せています・青い線は磁力線
      </div>
    </div>
  );
};

// F: 身の回り
const UseTitle: React.FC<{ t: number }> = ({ t }) => {
  const a = 52.8, b = 55.6;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const items = [["🎢", "フリーフォール"], ["🍳", "IH調理器"], ["🪙", "自動販売機"]];
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 760, opacity: o, fontFamily: FONT, color: "#fff", display: "flex", justifyContent: "center", gap: 40 }}>
      {items.map(([ic, lb], i) => {
        const g = interpolate(t, [a + 0.2 + i * 0.3, a + 0.6 + i * 0.3], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.8)) });
        return (
          <div key={lb} style={{ transform: `scale(${g})`, opacity: g, textAlign: "center", width: 300 }}>
            <div style={{ fontSize: 140 }}>{ic}</div>
            <div style={{ fontSize: 40, fontWeight: 900 }}>{lb}</div>
          </div>
        );
      })}
    </div>
  );
};

const FreeFall: React.FC<{ t: number }> = ({ t }) => {
  const a = 55.7, b = 60.5;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const ts = t - a;
  // 落ちる → 磁石の区間（y=1000〜1300）でゆっくりに
  const yTop = 680, yMag = 1020, yEnd = 1260;
  let y: number, v: number;
  const t1 = 1.0;
  if (ts < t1) { y = yTop + (yMag - yTop) * (ts / t1) ** 2; v = 2 * (yMag - yTop) * ts / t1 ** 2; }
  else { const u = Math.min(1, (ts - t1) / 1.8); y = yMag + (yEnd - yMag) * (1 - (1 - u) ** 2); v = (2 * (yMag - yTop) / t1) * (1 - u); }
  const kmh = Math.round((v / ((2 * (yMag - yTop)) / t1)) * 90);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", fontSize: 50, fontWeight: 900 }}><span style={{ color: YELLOW }}>①</span> フリーフォール</div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <rect x={490} y={640} width={100} height={700} fill="rgba(255,255,255,0.08)" stroke="#888" strokeWidth={4} />
        {Array.from({ length: 8 }, (_, i) => (
          <g key={i}>
            <rect x={470} y={1000 + i * 38} width={26} height={28} rx={4} fill={RED} />
            <rect x={584} y={1000 + i * 38} width={26} height={28} rx={4} fill={BLUE} />
          </g>
        ))}
        <text x={455} y={1160} fill="#ddd" fontSize={28} fontWeight={700} textAnchor="end" fontFamily={FONT}>磁石の列</text>
        <rect x={430} y={y - 50} width={220} height={60} rx={14} fill={YELLOW} />
        <rect x={530} y={y + 10} width={20} height={110} fill={COPPER} />
        <text x={640} y={y + 80} fill={COPPER} fontSize={28} fontWeight={700} fontFamily={FONT}>← 銅の板</text>
      </svg>
      <Panel style={{ left: 60, right: 60, top: 1400 }} border={YELLOW}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>銅の板が磁石のあいだを通ると、うず電流でブレーキ</div>
        <div style={{ fontSize: 46, fontWeight: 900, color: YELLOW, marginTop: 6, fontVariantNumeric: "tabular-nums" }}>時速 {kmh} km</div>
        <div style={{ fontSize: 30, fontWeight: 700, marginTop: 6 }}>触れないので すり減らない・電気がなくても効く</div>
      </Panel>
    </div>
  );
};

const IH: React.FC<{ t: number }> = ({ t }) => {
  const a = 60.6, b = 66.0;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const ts = t - a;
  const ph = Math.sin(ts * 2 * Math.PI * 1.2);
  const heat = interpolate(ts, [1.2, 4.0], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", fontSize: 50, fontWeight: 900 }}><span style={{ color: YELLOW }}>②</span> IH調理器</div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="hot" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#444" />
            <stop offset="1" stopColor={`rgb(${120 + 135 * heat},${60 + 40 * heat},${40})`} />
          </linearGradient>
        </defs>
        <path d="M 300 820 L 780 820 L 750 1000 L 330 1000 Z" fill="url(#hot)" stroke="#aaa" strokeWidth={4} />
        <rect x={250} y={1020} width={580} height={30} rx={10} fill="#222" stroke="#666" strokeWidth={3} />
        {Array.from({ length: 6 }, (_, i) => (
          <ellipse key={i} cx={540} cy={1090} rx={60 + i * 38} ry={14 + i * 3} fill="none" stroke={ORANGE} strokeWidth={5} opacity={0.8} />
        ))}
        <text x={540} y={1160} fill={ORANGE} fontSize={30} fontWeight={900} textAnchor="middle" fontFamily={FONT}>コイル（電流の向きが1秒に2万回以上入れかわる）</text>
        {[-1, 1].map((s) => (
          <path key={s} d={`M ${540 + s * 120} 1080 C ${540 + s * 120} ${960 - 60 * ph} ${540 + s * 30} ${960 - 60 * ph} ${540 + s * 30} 1080`} fill="none" stroke={BLUE} strokeWidth={4} opacity={0.8} />
        ))}
        {Array.from({ length: 3 }, (_, i) => (
          <ellipse key={i} cx={540} cy={990} rx={70 + i * 70} ry={10} fill="none" stroke={YELLOW} strokeWidth={4} strokeDasharray="14 10" strokeDashoffset={ts * 80 * (ph > 0 ? 1 : -1)} />
        ))}
        {heat > 0.3 && [380, 470, 560, 650, 720].map((x, i) => (
          <path key={x} d={`M ${x} ${790 - ((ts * 60 + i * 20) % 80)} q 14 -20 0 -40 q -14 -20 0 -40`} fill="none" stroke="rgba(255,255,255,0.5)" strokeWidth={5} opacity={heat} />
        ))}
      </svg>
      <Panel style={{ left: 60, right: 60, top: 1400 }} border={ORANGE}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>なべの底にうず電流（<span style={{ color: YELLOW }}>黄色</span>）が流れて、なべそのものが熱くなる</div>
        <div style={{ fontSize: 30, fontWeight: 700, marginTop: 6, opacity: 0.85 }}>だから、IHの上は手でさわっても熱くない（なべを下ろした直後をのぞく）</div>
      </Panel>
    </div>
  );
};

const Vending: React.FC<{ t: number }> = ({ t }) => {
  const a = 66.1, b = 71.5;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const ts = t - a;
  // 坂を転がる硬貨。磁石の前で、本物はゆっくりに → 受け取り口へ、ニセモノは速いまま → 返却口へ
  const path = (u: number) => [200 + 640 * u, 720 + 360 * u];
  const ur = Math.min(1, ts / 2.2 < 0.5 ? ts / 2.2 : 0.5 + (ts / 2.2 - 0.5) * 0.45);
  const uf = Math.min(1, ts / 1.5);
  const [rx, ry] = path(ur);
  const [fx, fy] = path(uf);
  const realX = rx - Math.max(0, ur - 0.85) * 0;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", fontSize: 50, fontWeight: 900 }}><span style={{ color: YELLOW }}>③</span> 自動販売機</div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={180} y1={740} x2={860} y2={1100} stroke="#aaa" strokeWidth={8} />
        <rect x={470} y={820} width={70} height={90} rx={10} fill={RED} transform="rotate(28 505 865)" />
        <text x={430} y={800} fill={RED} fontSize={30} fontWeight={900} fontFamily={FONT}>磁石</text>
        <circle cx={realX} cy={ry - 34} r={34} fill={COPPER} stroke="#fff" strokeWidth={3} />
        <circle cx={fx} cy={fy - 34 + 90} r={34} fill="#bbb" stroke="#fff" strokeWidth={3} opacity={ts > 0.5 ? 1 : 0} />
        <text x={880} y={1140} fill={GREEN} fontSize={34} fontWeight={900} fontFamily={FONT} textAnchor="end" opacity={ts > 2.4 ? 1 : 0}>○ 本物 → 受け取る</text>
        <text x={880} y={1230} fill={RED} fontSize={34} fontWeight={900} fontFamily={FONT} textAnchor="end" opacity={ts > 1.6 ? 1 : 0}>× ニセモノ → 返す</text>
      </svg>
      <Panel style={{ left: 60, right: 60, top: 1400 }} border={GREEN}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>硬貨を磁石の前に転がすと、金属の種類で遅くなり方がちがう</div>
        <div style={{ fontSize: 30, fontWeight: 700, marginTop: 6, opacity: 0.85 }}>その速さで、本物かどうかを見分けます</div>
      </Panel>
    </div>
  );
};

const End: React.FC<{ t: number }> = ({ t }) => {
  const a = 71.8, b = 76.6;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.4);
  const chips = ["フリーフォール", "電車のブレーキ", "IH調理器", "自動販売機", "金属探知機"];
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: 1330, opacity: o, display: "flex", flexWrap: "wrap", gap: 16, justifyContent: "center", fontFamily: FONT }}>
      {chips.map((c, i) => {
        const g = interpolate(t, [a + 0.4 + i * 0.25, a + 0.8 + i * 0.25], [0, 1], ease);
        return (
          <div key={c} style={{ opacity: g, transform: `translateY(${(1 - g) * 16}px)`, padding: "10px 26px 12px", borderRadius: 999, background: "rgba(8,9,12,0.75)",
            border: `3px solid ${COPPER}`, color: "#fff", fontSize: 40, fontWeight: 900 }}>{c}</div>
        );
      })}
    </div>
  );
};

export const EddyShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const s = shotAt(t);
  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], clamp);
  const still = s.still;
  const isStill = still !== undefined;
  const bgFrame = still ?? frame + 1;
  const kb = isStill ? interpolate(t, [s.start, s.end], [1.06, 1.16]) : 1;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(bgFrame)}.png`)} style={{ width: "100%", height: "100%", transform: `scale(${kb})`,
        filter: isStill ? "blur(14px) brightness(0.45)" : undefined }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.45) 100%)" }} />
      <HookTimer t={t} />
      <Compare t={t} />
      <Race t={t} frame={frame} />
      <Check t={t} frame={frame} />
      <Inside t={t} frame={frame} />
      <UseTitle t={t} />
      <FreeFall t={t} />
      <IH t={t} />
      <Vending t={t} />
      <End t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
