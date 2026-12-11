import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import script from "../../script.json";
import tl from "../../data/timeline.json";

const FONT = "'Noto Sans JP', sans-serif";
const INK = "#26231f", SUB = "#6b645a", ORANGE = "#e8742a", GREEN = "#2e9e5b", RED = "#d64545", BLUE = "#2f6fb5", PAPER = "#fffdf8";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Slide = { type: string; [k: string]: any };
type Line = { id: string; text: string; slide: Slide | null; demo: { src: string; from: number; to: number } | null; chapter: string };
const LINES = script.lines as unknown as Line[];
const T = tl.lines as { id: string; a: number; b: number }[];
const pad = (n: number) => String(n).padStart(4, "0");
const SRC_N: Record<string, number> = { coins: 1313, polygon: 480, eggspin: 1030 };

const ease = (lt: number, d = 0.35) => interpolate(lt, [0, d], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });

// ---------------------------------------------------------------- スライドの部品
const Title: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ textAlign: "center", opacity: ease(lt), transform: `translateY(${(1 - ease(lt)) * 20}px)` }}>
    <div style={{ fontSize: 120, fontWeight: 900, color: INK, letterSpacing: 4 }}>{s.title}</div>
    <div style={{ height: 10, width: 520, background: ORANGE, margin: "18px auto", borderRadius: 5 }} />
    <div style={{ fontSize: 50, fontWeight: 700, color: SUB }}>{s.sub}</div>
  </div>
);
const Question: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ textAlign: "center", opacity: ease(lt), transform: `scale(${0.94 + 0.06 * ease(lt)})` }}>
    <div style={{ display: "inline-block", fontSize: 44, fontWeight: 900, color: "#fff", background: ORANGE, borderRadius: 40, padding: "6px 34px", marginBottom: 26 }}>Q</div>
    <div style={{ fontSize: 84, fontWeight: 900, color: INK, whiteSpace: "pre-line", lineHeight: 1.3 }}>{s.q}</div>
  </div>
);
const Big: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ textAlign: "center" }}>
    <div style={{ fontSize: 170, fontWeight: 900, color: ORANGE, transform: `scale(${0.7 + 0.3 * ease(lt, 0.4)})`, opacity: ease(lt, 0.2) }}>{s.value}</div>
    <div style={{ fontSize: 60, fontWeight: 900, color: INK, opacity: ease(lt - 0.3) }}>{s.note}</div>
  </div>
);
const Chapter: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ textAlign: "center", opacity: ease(lt) }}>
    <div style={{ fontSize: 60, fontWeight: 900, color: ORANGE, letterSpacing: 6 }}>CHAPTER {String(s.no).padStart(2, "0")}</div>
    <div style={{ fontSize: 110, fontWeight: 900, color: INK, marginTop: 10, transform: `translateX(${(1 - ease(lt)) * -40}px)` }}>{s.title}</div>
  </div>
);
const Formula: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ textAlign: "center" }}>
    <div style={{ display: "inline-block", fontSize: 76, fontWeight: 900, color: INK, background: PAPER, border: `5px solid ${INK}`, borderRadius: 24,
      padding: "34px 54px", opacity: ease(lt), transform: `translateY(${(1 - ease(lt)) * 16}px)` }}>{s.f}</div>
    <div style={{ fontSize: 48, fontWeight: 700, color: ORANGE, marginTop: 34, opacity: ease(lt - 0.4) }}>{s.note}</div>
  </div>
);
const TwoBox: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ display: "flex", gap: 50, justifyContent: "center" }}>
    {[s.a, s.b].map((b: string[], i: number) => (
      <div key={i} style={{ width: 460, padding: "34px 20px", borderRadius: 28, background: PAPER, border: `5px solid ${i ? BLUE : ORANGE}`, textAlign: "center",
        opacity: ease(lt - i * 0.8), transform: `translateY(${(1 - ease(lt - i * 0.8)) * 20}px)` }}>
        <div style={{ fontSize: 70, fontWeight: 900, color: i ? BLUE : ORANGE }}>{b[0]}</div>
        <div style={{ fontSize: 44, fontWeight: 700, color: INK, whiteSpace: "pre-line", marginTop: 12, lineHeight: 1.4 }}>{b[1]}</div>
      </div>
    ))}
  </div>
);
const Teeth: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => {
  const dx = s.push ? Math.min(14, lt * 6) * (1 + 0.25 * Math.sin(lt * 18)) : 0;
  const zig = (y: number, up: boolean, off: number) => {
    let d = `M -20 ${y}`;
    for (let x = -20; x < 920; x += 46) d += ` L ${x + 14 + off} ${up ? y - 26 - ((x * 7) % 13) : y + 26 + ((x * 5) % 11)} L ${x + 46 + off} ${y}`;
    return d;
  };
  return (
    <div style={{ textAlign: "center", opacity: ease(lt) }}>
      <svg width={900} height={460} viewBox="0 0 900 460">
        <defs><clipPath id="cc"><rect x={0} y={0} width={900} height={460} rx={30} /></clipPath></defs>
        <g clipPath="url(#cc)">
          <rect x={0} y={0} width={900} height={460} fill="#f2ece0" />
          <path d={zig(220, false, dx) + ` L 920 0 L -20 0 Z`} fill="#3d6fa8" />
          <path d={zig(236, true, 0) + ` L 920 460 L -20 460 Z`} fill="#a7713f" />
          <text x={40} y={70} fill="#fff" fontSize={40} fontWeight={900}>本の表面</text>
          <text x={40} y={420} fill="#fff" fontSize={40} fontWeight={900}>机の表面</text>
          {s.push ? <g><line x1={560} y1={110} x2={760 + dx * 3} y2={110} stroke={ORANGE} strokeWidth={12} /><polygon points={`${770 + dx * 3},88 ${770 + dx * 3},132 ${810 + dx * 3},110`} fill={ORANGE} /></g> : null}
        </g>
      </svg>
      <div style={{ fontSize: 50, fontWeight: 900, color: INK, marginTop: 14 }}>{s.label}</div>
    </div>
  );
};
const Graph: React.FC<{ s: Slide; lt: number }> = ({ lt }) => {
  const p = interpolate(lt, [0.2, 3.2], [0, 1], clamp);
  const pts: [number, number][] = [];
  for (let i = 0; i <= 100; i++) {
    const x = i / 100;
    const y = x < 0.45 ? x / 0.45 : x < 0.5 ? 1 - (x - 0.45) / 0.05 * 0.3 : 0.7 + 0.02 * Math.sin(x * 60);
    if (x <= p) pts.push([80 + x * 760, 380 - y * 290]);
  }
  return (
    <div style={{ textAlign: "center", opacity: ease(lt) }}>
      <svg width={900} height={460} viewBox="0 0 900 460">
        <line x1={80} y1={380} x2={860} y2={380} stroke={INK} strokeWidth={5} />
        <line x1={80} y1={380} x2={80} y2={40} stroke={INK} strokeWidth={5} />
        <text x={860} y={425} textAnchor="end" fontSize={42} fontWeight={900} fill={SUB}>引く力 →</text>
        <text x={95} y={40} fontSize={42} fontWeight={900} fill={SUB}>摩擦力</text>
        <polyline points={pts.map((q) => q.join(",")).join(" ")} fill="none" stroke={ORANGE} strokeWidth={9} strokeLinejoin="round" />
        {p > 0.47 ? <text x={420} y={75} fontSize={46} fontWeight={900} fill={ORANGE}>静止摩擦（最大）</text> : null}
        {p > 0.7 ? <text x={600} y={150} fontSize={46} fontWeight={900} fill={BLUE}>動摩擦</text> : null}
        {p > 0.47 ? <text x={400} y={350} fontSize={42} fontWeight={900} fill={INK}>動き出す！</text> : null}
      </svg>
    </div>
  );
};
const Area: React.FC<{ s: Slide; lt: number }> = ({ lt }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", opacity: ease(lt) }}>
  <div style={{ fontSize: 58, fontWeight: 900, color: ORANGE, marginBottom: 20, opacity: ease(lt - 1.0) }}>摩擦の合計は ほぼ同じ</div>
  <div style={{ display: "flex", gap: 70, justifyContent: "center", alignItems: "flex-end" }}>
    {[0, 1].map((i) => (
      <div key={i} style={{ textAlign: "center" }}>
        <svg width={380} height={340} viewBox="0 0 380 340">
          <rect x={0} y={290} width={380} height={50} fill="#a7713f" rx={6} />
          {i === 0 ? <rect x={60} y={230} width={260} height={60} fill="#3d6fa8" rx={6} /> : <rect x={165} y={40} width={50} height={250} fill="#3d6fa8" rx={6} />}
          {Array.from({ length: i === 0 ? 8 : 2 }, (_, k) => {
            const x = i === 0 ? 80 + k * 31 : 177 + k * 26;
            const h = i === 0 ? 18 : 60;
            return <line key={k} x1={x} y1={292} x2={x} y2={292 + h * ease(lt - 0.5)} stroke={ORANGE} strokeWidth={6} />;
          })}
        </svg>
        <div style={{ fontSize: 42, fontWeight: 900, color: INK }}>{i === 0 ? "寝かせる：広く・弱く" : "立てる：せまく・強く"}</div>
      </div>
    ))}
  </div>
  </div>
);
const Table: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => {
  const rows = s.rows as (number | string)[][];
  const max = Math.max(...rows.map((r) => (typeof r[1] === "number" ? (r[1] as number) : 0)));
  return (
    <div style={{ width: 960, margin: "0 auto" }}>
      {s.head ? <div style={{ display: "flex", fontSize: 36, fontWeight: 700, color: SUB, padding: "0 24px 10px" }}><div style={{ flex: 1 }}>{s.head[0]}</div>{s.head.slice(1).map((h: string, j: number) => <div key={j} style={{ width: s.head.length > 2 ? 220 : undefined, textAlign: "right" }}>{h}</div>)}</div> : null}
      {rows.map((r, i) => {
        const o = ease(lt - 0.25 * i);
        const hl = s.hl === i;
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, padding: "14px 24px", marginBottom: 12, borderRadius: 18, opacity: o,
            background: hl ? "#fde7d6" : PAPER, border: `3px solid ${hl ? ORANGE : "#e4dccd"}` }}>
            <div style={{ width: 400, fontSize: 44, fontWeight: 700, color: INK }}>{r[0]}</div>
            {typeof r[1] === "number" ? (
              <>
                <div style={{ flex: 1, height: 30, background: "#eee6d8", borderRadius: 15 }}>
                  <div style={{ width: `${((r[1] as number) / max) * 100 * o}%`, height: "100%", background: ORANGE, borderRadius: 15 }} />
                </div>
                <div style={{ width: 120, textAlign: "right", fontSize: 48, fontWeight: 900, color: INK }}>{r[1]}</div>
              </>
            ) : r.length > 2 ? <><div style={{ flex: 1 }} />{r.slice(1).map((c, j) => <div key={j} style={{ width: 220, textAlign: "right", fontSize: 52, fontWeight: 900, color: hl ? ORANGE : INK }}>{c}</div>)}</> : <div style={{ flex: 1, textAlign: "right", fontSize: 52, fontWeight: 900, color: hl ? ORANGE : INK }}>{r[1]}</div>}
          </div>
        );
      })}
      {typeof rows[0][1] === "number" ? <div style={{ textAlign: "right", fontSize: 30, color: SUB, marginTop: 6 }}>摩擦係数 μ（目安）</div> : null}
    </div>
  );
};
const Bars: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => {
  const rows = s.rows as [string, number][];
  return (
    <div style={{ width: 1000, margin: "0 auto" }}>
      <div style={{ fontSize: 40, fontWeight: 700, color: SUB, marginBottom: 20 }}>{s.title ?? "動かすのに必要な力（重さに対して）"}</div>
      {rows.map((r, i) => {
        const o = ease(lt - 0.4 * i, 0.6);
        const hl = s.hl === i;
        return (
          <div key={i} style={{ marginBottom: 26, opacity: Math.min(1, o * 2) }}>
            <div style={{ fontSize: 42, fontWeight: 700, color: hl ? ORANGE : INK }}>{r[0]}</div>
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
              <div style={{ width: `${Math.max(0.6, (r[1] / (s.max ?? 35)) * 78) * o}%`, height: 54, borderRadius: 12, background: i === 0 ? RED : i === 1 ? GREEN : BLUE }} />
              <div style={{ fontSize: 56, fontWeight: 900, color: INK }}>{r[1]}{s.unit}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};
const Wheel: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => {
  const R = 150, x = 200 + 260 * (1 - Math.abs((((lt * 70) / 260) % 2) - 1)), ang = ((x - 250) / R) * 57.3;
  return (
    <div style={{ textAlign: "center", opacity: ease(lt) }}>
      <svg width={900} height={430} viewBox="0 0 900 430">
        <rect x={0} y={360} width={900} height={70} fill="#a7713f" rx={8} />
        <g transform={`translate(${x} ${360 - R}) rotate(${ang})`}>
          <circle r={R} fill="#c8502a" stroke={INK} strokeWidth={6} />
          <circle r={22} fill="#ddd" stroke={INK} strokeWidth={4} />
          {[0, 60, 120].map((a) => <line key={a} x1={0} y1={0} x2={Math.cos((a * Math.PI) / 180) * R} y2={Math.sin((a * Math.PI) / 180) * R} stroke="#fff" strokeWidth={4} opacity={0.6} />)}
        </g>
        {s.dent ? <ellipse cx={x} cy={362} rx={70} ry={10} fill="#7a4f2a" /> : null}
        <circle cx={x} cy={360} r={14} fill={GREEN} stroke="#fff" strokeWidth={4} />
        <text x={x} y={418} textAnchor="middle" fontSize={34} fontWeight={900} fill="#fff">{s.dent ? "わずかにへこむ" : "ここは止まっている"}</text>
        {s.dent ? null : <g><line x1={x} y1={360 - 2 * R} x2={x + 130} y2={360 - 2 * R} stroke={BLUE} strokeWidth={8} />
        <polygon points={`${x + 130},${360 - 2 * R - 16} ${x + 130},${360 - 2 * R + 16} ${x + 160},${360 - 2 * R}`} fill={BLUE} />
        <text x={x + 170} y={360 - 2 * R + 12} fontSize={32} fontWeight={700} fill={BLUE}>上は2倍の速さ</text></g>}
      </svg>
    </div>
  );
};
const PolyIcon: React.FC<{ n: number; col: string; size?: number }> = ({ n, col, size = 110 }) => {
  if (n === 0) return <svg width={size} height={size}><circle cx={size / 2} cy={size / 2} r={size * 0.42} fill="none" stroke={col} strokeWidth={7} /></svg>;
  const pts = Array.from({ length: n }, (_, k) => {
    const a = Math.PI / 2 + Math.PI / n + (2 * Math.PI * k) / n;
    return `${size / 2 + Math.cos(a) * size * 0.42},${size / 2 + Math.sin(a) * size * 0.42}`;
  }).join(" ");
  return <svg width={size} height={size}><polygon points={pts} fill="none" stroke={col} strokeWidth={7} strokeLinejoin="round" /></svg>;
};
const Polys: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => {
  const ns = [3, 4, 6, 8, 12, 16, 36, 0];
  const lim = s.upto === 0 ? 99 : s.upto;
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 18, justifyContent: "center", width: 1000, margin: "0 auto" }}>
      {ns.map((n, i) => {
        const shown = (n === 0 ? 99 : n) <= lim && (!s.step || lt > s.step * i);
        const rolls = n === 0 || n >= 16;
        const col = !shown ? "#c9c1b3" : rolls ? GREEN : RED;
        return (
          <div key={i} style={{ width: 220, padding: "14px 0", borderRadius: 22, background: PAPER, border: `4px solid ${shown ? col : "#e4dccd"}`, textAlign: "center",
            opacity: shown ? (s.step ? 1 : ease(lt - 0.12 * i)) : 0.5 }}>
            <PolyIcon n={n} col={col} />
            <div style={{ fontSize: 44, fontWeight: 900, color: col }}>{n === 0 ? "円" : `${n}角形`} {shown ? (rolls ? "○" : "×") : ""}</div>
          </div>
        );
      })}
    </div>
  );
};
const Tip: React.FC<{ s: Slide; lt: number }> = ({ lt }) => {
  const slope = 12, n = 6;
  const tilt = Math.min(1, Math.max(0, (lt - 0.8) / 2.0));
  const r = 120;
  const cx = 450, cy = 300;
  const pts = Array.from({ length: n }, (_, k) => {
    const a = Math.PI / 2 + Math.PI / n + (2 * Math.PI * k) / n;
    return [Math.cos(a) * r, Math.sin(a) * r];
  });
  const piv = [Math.cos(Math.PI / 2 - Math.PI / n) * r, Math.sin(Math.PI / 2 - Math.PI / n) * r];
  const extra = 30 * tilt;
  const gx = cx + r * Math.cos(Math.PI / n) * Math.sin((slope * Math.PI) / 180);
  return (
    <div style={{ textAlign: "center", opacity: ease(lt) }}>
      <svg width={900} height={470} viewBox="0 0 900 470">
        <g transform={`rotate(${slope} ${cx} ${cy + r * Math.cos(Math.PI / n)})`}>
          <rect x={-100} y={cy + r * Math.cos(Math.PI / n)} width={1100} height={200} fill="#a7713f" />
          <g transform={`translate(${cx} ${cy}) translate(${piv[0]} ${piv[1]}) rotate(${-extra * 0}) translate(${-piv[0]} ${-piv[1]})`}>
            <polygon points={pts.map((p) => p.join(",")).join(" ")} fill="#d9a441" stroke={INK} strokeWidth={6} />
            <circle r={12} fill={INK} />
            <circle cx={piv[0]} cy={piv[1]} r={12} fill={GREEN} />
          </g>
        </g>
        <line x1={gx} y1={cy - 160} x2={gx} y2={cy + 200} stroke={BLUE} strokeWidth={6} strokeDasharray="14 10" />
        <text x={gx - 20} y={cy - 170} textAnchor="end" fontSize={34} fontWeight={900} fill={BLUE}>重心の真下</text>
        
      </svg>
      <div style={{ fontSize: 46, fontWeight: 900, color: INK }}>重心の真下が、<span style={{ color: GREEN }}>下の角</span>より坂の下に出ると転がる</div>
    </div>
  );
};
const Egg: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => {
  const shell = s.inner ? Math.max(0, 1 - lt * 2) * 80 : lt * 160;
  const inner = s.inner ? lt * 90 : s.raw ? lt * (s.brake ? 40 : 15) : lt * 160;
  return (
    <div style={{ textAlign: "center", opacity: ease(lt) }}>
      <svg width={700} height={460} viewBox="-350 -230 700 460">
        <g transform={`rotate(${shell})`}>
          <ellipse rx={190} ry={230 - 10} fill="#e9dcc6" stroke={INK} strokeWidth={8} />
          <line x1={0} y1={-220} x2={0} y2={-170} stroke={INK} strokeWidth={10} />
        </g>
        <g transform={`rotate(${inner})`}>
          <ellipse rx={165} ry={195} fill={s.raw ? "rgba(255,240,200,0.95)" : "#f6f1e6"} />
          <circle r={70} fill="#f2a31b" />
          <line x1={0} y1={-70} x2={0} y2={-185} stroke={s.raw ? "#c07a00" : "#999"} strokeWidth={8} strokeDasharray="16 12" />
        </g>
        {s.brake ? <text x={0} y={10} textAnchor="middle" fontSize={56} fontWeight={900} fill={RED}>ブレーキ</text> : null}
      </svg>
      <div style={{ fontSize: 56, fontWeight: 900, color: s.raw ? RED : GREEN, whiteSpace: "pre-line", lineHeight: 1.3 }}>
        {s.inner ? "殻が止まっても、\n中身はまだ回っている" : s.raw ? "生卵：殻だけ回る・中身は遅れる" : "ゆで卵：全部いっしょに回る"}
      </div>
    </div>
  );
};
const Summary: React.FC<{ s: Slide; lt: number }> = ({ s, lt }) => (
  <div style={{ width: 1300, margin: "0 auto" }}>
    <div style={{ fontSize: 70, fontWeight: 900, color: INK, marginBottom: 24 }}>まとめ</div>
    {(s.items as string[]).map((it, i) => {
      const on = i < s.n;
      const cur = i === s.n - 1;
      return (
        <div key={i} style={{ fontSize: 48, fontWeight: cur ? 900 : 700, color: on ? INK : "#c9c1b3", padding: "12px 26px", marginBottom: 12, borderRadius: 18,
          background: cur ? "#fde7d6" : "transparent", borderLeft: `10px solid ${on ? ORANGE : "#e4dccd"}`, opacity: cur ? ease(lt) : 1 }}>{it}</div>
      );
    })}
  </div>
);

export const SlideView: React.FC<{ s: Slide | null; lt: number }> = ({ s, lt }) => {
  if (!s) return null;
  const M: Record<string, React.FC<{ s: Slide; lt: number }>> = { title: Title, question: Question, big: Big, chapter: Chapter, formula: Formula, twobox: TwoBox,
    teeth: Teeth, graph: Graph, area: Area, table: Table, bars: Bars, wheel: Wheel, polys: Polys, tip: Tip, egg: Egg, summary: Summary };
  const C = M[s.type];
  return C ? <C s={s} lt={lt} /> : null;
};

// ---------------------------------------------------------------- 実験映像（Blender のフレーム）
const Demo: React.FC<{ d: Line["demo"]; lt: number }> = ({ d, lt }) => {
  if (!d) return null;
  const st = Math.min(d.to, d.from + lt);
  const f = Math.max(1, Math.min(SRC_N[d.src], Math.floor(st * 24) + 1));
  const label = d.src === "coins" ? "実験：本を引く" : d.src === "polygon" ? "実験：坂に置く" : "実験：卵を回す";
  return (
    <div style={{ position: "absolute", right: 100, top: 70, width: 530, height: 942, borderRadius: 26, overflow: "hidden", boxShadow: "0 14px 40px rgba(0,0,0,0.25)",
      opacity: ease(lt, 0.25), border: "6px solid #fff" }}>
      <Img src={staticFile(`${d.src}/f${pad(f)}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <div style={{ position: "absolute", top: 18, left: 18, fontSize: 30, fontWeight: 900, color: "#fff", background: "rgba(232,116,42,0.95)", padding: "6px 18px", borderRadius: 14 }}>{label}</div>
    </div>
  );
};

export const FrictionLong: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  let k = 0;
  for (let i = 0; i < T.length; i++) if (t >= T[i].a - 0.15) k = i;
  const line = LINES[k], tm = T[k];
  const lt = t - tm.a + 0.15;
  // 実験映像は、同じ映像が続く行ではつなげて流す
  let demoLine = line, demoT = lt;
  if (line.demo) {
    let j = k;
    while (j > 0 && LINES[j - 1].demo && LINES[j - 1].demo!.src === line.demo.src && LINES[j - 1].demo!.from === line.demo.from) j--;
    demoT = t - T[j].a + 0.15;
  }
  const hasDemo = !!line.demo;
  const subEnd = Math.min(tm.b + 0.4, T[k + 1] ? T[k + 1].a - 0.1 : 1e9);
  const subO = Math.min(interpolate(t - tm.a, [-0.1, 0.1], [0, 1], clamp), interpolate(subEnd - t, [0, 0.12], [0, 1], clamp));
  const fadeIn = interpolate(frame, [0, 12], [0, 1], clamp);
  const fadeOut = interpolate(frame, [durationInFrames - 30, durationInFrames - 1], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(160deg, #f7f2e8 0%, #efe7d8 100%)", fontFamily: FONT, opacity: Math.min(fadeIn, fadeOut) }}>
      <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(0,0,0,0.035) 2px, transparent 2px), linear-gradient(90deg, rgba(0,0,0,0.035) 2px, transparent 2px)", backgroundSize: "60px 60px" }} />
      <div style={{ position: "absolute", top: 34, left: 60, fontSize: 30, fontWeight: 700, color: SUB, display: "flex", alignItems: "center", gap: 14 }}>
        <div style={{ width: 14, height: 14, borderRadius: 7, background: ORANGE }} />{line.chapter}
      </div>
      <div style={{ position: "absolute", left: 60, right: hasDemo ? 700 : 60, top: 90, bottom: 210, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ transform: hasDemo ? "scale(0.95)" : "scale(1.25)" }}><SlideView s={line.slide} lt={lt} /></div>
      </div>
      <Demo d={demoLine.demo} lt={demoT} />
      <div style={{ position: "absolute", left: 60, right: hasDemo ? 700 : 60, bottom: 48, minHeight: 120, display: "flex", alignItems: "center", justifyContent: "center", opacity: subO }}>
        <div style={{ background: "rgba(38,35,31,0.9)", color: "#fff", fontSize: 46, fontWeight: 700, lineHeight: 1.45, padding: "16px 34px", borderRadius: 20, textAlign: "center", maxWidth: "100%" }}>
          {line.text}
        </div>
      </div>
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
