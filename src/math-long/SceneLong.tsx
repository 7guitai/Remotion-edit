import React from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, serif } from "../math-shorts/kit";
import { LongProps } from "./timeline";

// JSON の scene 指定だけで描ける汎用ロング（1時間級の「完全解説」用）
// 1文＝1音声。scene がある文で画面が切り替わり、ない文は前の画面のまま字幕だけ変わる。

export type Scene =
  | { type: "chapter"; no: number; title: string }
  | { type: "big"; main: string; sub?: string }
  | { type: "quote"; quote: string; who?: string }
  | { type: "tex"; tex: string; caption?: string }
  | { type: "list"; title?: string; items: string[] }
  | { type: "timeline"; items: [string, string][] }
  | { type: "diagram"; name: string };

const BGM_VOLUME = 0.05;
const W = 1920;
const H = 1080;
const ease = (x: number) => {
  const t = Math.min(1, Math.max(0, x));
  return t * t * (3 - 2 * t);
};
const fadeIn = (t: number, d = 0.5) => ease(t / d);

const Tex: React.FC<{ src: string; size: number }> = ({ src, size }) => (
  <span style={{ fontSize: size }} dangerouslySetInnerHTML={{ __html: katex.renderToString(src, { throwOnError: false }) }} />
);

const center: React.CSSProperties = {
  position: "absolute",
  left: 0,
  top: 0,
  width: W,
  height: 860,
  display: "flex",
  flexDirection: "column",
  alignItems: "center",
  justifyContent: "center",
  fontFamily: serif,
  fontWeight: 700,
  color: C.white,
  textAlign: "center",
};

// ---------- 図 ----------
const isPrime = (n: number) => {
  if (n < 2) return false;
  for (let d = 2; d * d <= n; d++) if (n % d === 0) return false;
  return true;
};
const ZEROS = [14.13, 21.02, 25.01, 30.42, 32.94, 37.59, 40.92, 43.33, 48.01, 49.77];

const Diagram: React.FC<{ name: string; t: number }> = ({ name, t }) => {
  if (name === "primes") {
    const cells = Array.from({ length: 100 }, (_, i) => i + 1);
    return (
      <svg width={W} height={860}>
        {cells.map((n, i) => {
          const x = 610 + (i % 10) * 70;
          const y = 90 + Math.floor(i / 10) * 70;
          const on = isPrime(n) && t > 0.3 + i * 0.03;
          return (
            <g key={n}>
              <rect x={x} y={y} width={62} height={62} rx={8} fill={on ? C.a : "#1b1b1b"} />
              <text x={x + 31} y={y + 42} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={28} fill={on ? "#1a1205" : "#777"}>
                {n}
              </text>
            </g>
          );
        })}
      </svg>
    );
  }
  if (name === "primecount") {
    // π(x) と x/ln x（x ≤ 1000）
    const X0 = 260, Y0 = 760, SX = 1.4, SY = 3.4;
    let c = 0;
    const steps: string[] = [];
    const k = ease(t / 3);
    for (let x = 2; x <= 1000 * k; x++) {
      if (isPrime(x)) {
        c++;
        steps.push(`${X0 + x * SX},${Y0 - (c - 1) * SY} ${X0 + x * SX},${Y0 - c * SY}`);
      } else steps.push(`${X0 + x * SX},${Y0 - c * SY}`);
    }
    const approx = Array.from({ length: Math.floor(998 * k) }, (_, i) => {
      const x = i + 3;
      return `${X0 + x * SX},${Y0 - (x / Math.log(x)) * SY}`;
    });
    return (
      <svg width={W} height={860}>
        <line x1={X0} y1={Y0} x2={X0 + 1450} y2={Y0} stroke="#555" strokeWidth={3} />
        <line x1={X0} y1={Y0} x2={X0} y2={Y0 - 620} stroke="#555" strokeWidth={3} />
        <polyline points={steps.join(" ")} fill="none" stroke={C.a} strokeWidth={4} />
        <polyline points={approx.join(" ")} fill="none" stroke={C.b} strokeWidth={4} strokeDasharray="12 10" />
        <text x={X0 + 20} y={Y0 - 560} fontFamily={serif} fontWeight={700} fontSize={44} fill={C.a}>実際の素数の個数</text>
        <text x={X0 + 20} y={Y0 - 500} fontFamily={serif} fontWeight={700} fontSize={44} fill={C.b}>ガウスの見積もり N÷log N</text>
        <text x={X0 + 1400} y={Y0 + 55} textAnchor="end" fontFamily={serif} fontWeight={700} fontSize={36} fill="#aaa">N = 1000</text>
      </svg>
    );
  }
  if (name === "zeros") {
    const X = 960, Y0 = 800, SY = 14;
    return (
      <svg width={W} height={860}>
        <rect x={X - 260} y={60} width={520} height={Y0 - 60} fill="#111" />
        <line x1={X - 260} y1={60} x2={X - 260} y2={Y0} stroke="#555" strokeWidth={3} />
        <line x1={X + 260} y1={60} x2={X + 260} y2={Y0} stroke="#555" strokeWidth={3} />
        <line x1={X} y1={60} x2={X} y2={Y0} stroke={C.b} strokeWidth={4} strokeDasharray="14 10" />
        <line x1={X - 400} y1={Y0} x2={X + 400} y2={Y0} stroke="#777" strokeWidth={3} />
        <text x={X - 260} y={Y0 + 50} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={36} fill="#aaa">0</text>
        <text x={X} y={Y0 + 50} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={36} fill={C.b}>1/2</text>
        <text x={X + 260} y={Y0 + 50} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={36} fill="#aaa">1</text>
        {ZEROS.map((z, i) => (
          <circle key={z} cx={X} cy={Y0 - z * SY} r={14} fill={C.a} opacity={ease((t - 0.4 - i * 0.35) / 0.3)} />
        ))}
        <text x={X + 300} y={140} fontFamily={serif} fontWeight={700} fontSize={40} fill={C.a}>自明でない零点</text>
        <text x={X + 300} y={195} fontFamily={serif} fontWeight={700} fontSize={34} fill="#bbb">すべて 1/2 の線の上？</text>
      </svg>
    );
  }
  if (name === "waves") {
    const N = Math.min(8, 1 + Math.floor(t / 0.8));
    const pts = (fn: (x: number) => number) =>
      Array.from({ length: 300 }, (_, i) => `${260 + i * 4.67},${430 - fn(i / 300) * 120}`).join(" ");
    return (
      <svg width={W} height={860}>
        {Array.from({ length: N }, (_, k) => (
          <polyline key={k} points={pts((x) => Math.sin(2 * Math.PI * (k + 1) * x * 1.7 + k) / (k + 1))} fill="none" stroke="#444" strokeWidth={2} />
        ))}
        <polyline
          points={pts((x) => Array.from({ length: N }, (_, k) => Math.sin(2 * Math.PI * (k + 1) * x * 1.7 + k) / (k + 1)).reduce((a, b) => a + b, 0))}
          fill="none"
          stroke={C.a}
          strokeWidth={5}
        />
        <text x={960} y={760} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={44} fill="#ccc">
          波を {N} 本 足し合わせる
        </text>
      </svg>
    );
  }
  if (name === "lean") {
    const code = [
      "theorem riemann_hypothesis :",
      "  ∀ s : ℂ, riemannZeta s = 0 →",
      "    ¬ trivialZero s → s.re = 1 / 2 := by",
      "  intro s hs hnt",
      "  have h₁ := zeroFree_strip s hs",
      "  rcases explicitFormula s with ⟨ψ, hψ⟩",
      "  apply le_antisymm",
      "  · exact bound_left hψ hnt",
      "  · exact bound_right hψ hnt",
      "  simp [Complex.ext_iff] at *",
      "  linarith",
    ];
    const scroll = (t * 26) % 60;
    return (
      <svg width={W} height={860}>
        <defs>
          <clipPath id="leanclip">
            <rect x={360} y={90} width={1200} height={680} />
          </clipPath>
        </defs>
        <rect x={360} y={70} width={1200} height={720} rx={18} fill="#0d1117" stroke="#333" strokeWidth={3} />
        <g clipPath="url(#leanclip)">
        {Array.from({ length: 22 }, (_, i) => {
          const line = code[i % code.length];
          return (
            <text key={i} x={410} y={130 + i * 46 - scroll} fontFamily="monospace" fontSize={32} fill={i % code.length < 3 ? C.b : "#9aa4b1"} opacity={0.9}>
              {line}
            </text>
          );
        })}
        </g>
        <text x={960} y={840} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={34} fill="#888">
          （イメージ。実際のコードではない）
        </text>
      </svg>
    );
  }
  if (name === "abc") {
    return (
      <div style={center}>
        <div style={{ fontSize: 150, opacity: fadeIn(t) }}>
          <span style={{ color: C.a }}>1</span> + <span style={{ color: C.a }}>8</span> = <span style={{ color: C.b }}>9</span>
        </div>
        <div style={{ fontSize: 64, marginTop: 30, opacity: fadeIn(t - 1) }}>
          1 ・ 2×2×2 ・ 3×3 → 素因数は 2 と 3
        </div>
        <div style={{ fontSize: 72, marginTop: 30, color: C.a, opacity: fadeIn(t - 2) }}>
          2 × 3 = 6 ＜ 9 ← まれな「例外」
        </div>
      </div>
    );
  }
  if (name === "proofsize") {
    const rows: [string, number, string][] = [
      ["リーマンの論文（1859）", 8, "約8ページ"],
      ["望月のabc論文（2012）", 500, "500ページ超"],
      ["AIの証明を人が読むと", 250000, "約25万ページ相当"],
    ];
    const k = ease(t / 2);
    return (
      <svg width={W} height={860}>
        {rows.map(([label, v, txt], i) => {
          const w = (Math.log10(v) / Math.log10(250000)) * 1000 * k;
          const y = 200 + i * 200;
          return (
            <g key={label}>
              <text x={300} y={y - 20} fontFamily={serif} fontWeight={700} fontSize={44} fill="#ddd">{label}</text>
              <rect x={300} y={y} width={Math.max(8, w)} height={70} rx={10} fill={i === 2 ? C.a : C.b} />
              <text x={320 + Math.max(8, w)} y={y + 52} fontFamily={serif} fontWeight={700} fontSize={48} fill={i === 2 ? C.a : C.b}>{txt}</text>
            </g>
          );
        })}
        <text x={300} y={820} fontFamily={serif} fontWeight={700} fontSize={30} fill="#888">（長さは対数の目盛り）</text>
      </svg>
    );
  }
  return null;
};

// ---------- 画面 ----------
const SceneView: React.FC<{ scene: Scene; t: number }> = ({ scene, t }) => {
  const o = fadeIn(t);
  switch (scene.type) {
    case "chapter":
      return (
        <div style={{ ...center, opacity: o }}>
          <div style={{ fontSize: 56, color: C.a, letterSpacing: "0.3em" }}>第{scene.no}章</div>
          <div style={{ width: 120 * ease(t / 0.8), height: 3, background: C.a, margin: "34px 0" }} />
          <div style={{ fontSize: 110 }}>{scene.title}</div>
        </div>
      );
    case "big":
      return (
        <div style={{ ...center, opacity: o }}>
          <div style={{ fontSize: scene.main.length > 8 ? 130 : 190, color: C.a, transform: `scale(${0.94 + 0.06 * ease(t / 0.6)})` }}>{scene.main}</div>
          {scene.sub ? <div style={{ fontSize: 60, marginTop: 30, opacity: fadeIn(t - 0.4) }}>{scene.sub}</div> : null}
        </div>
      );
    case "quote":
      return (
        <div style={{ ...center, opacity: o, padding: "0 220px", boxSizing: "border-box" }}>
          <div style={{ fontSize: 140, color: C.a, lineHeight: 0.6 }}>“</div>
          <div style={{ fontSize: scene.quote.length > 40 ? 58 : 72, lineHeight: 1.5 }}>{scene.quote}</div>
          {scene.who ? <div style={{ fontSize: 44, color: C.b, marginTop: 40, opacity: fadeIn(t - 0.5) }}>― {scene.who}</div> : null}
        </div>
      );
    case "tex":
      return (
        <div style={{ ...center, opacity: o }}>
          <Tex src={scene.tex} size={96} />
          {scene.caption ? <div style={{ fontSize: 54, marginTop: 50, color: "#ccc", opacity: fadeIn(t - 0.5) }}>{scene.caption}</div> : null}
        </div>
      );
    case "list":
      return (
        <div style={{ ...center, alignItems: "flex-start", paddingLeft: 420, boxSizing: "border-box", opacity: o }}>
          {scene.title ? <div style={{ fontSize: 68, color: C.a, marginBottom: 40 }}>{scene.title}</div> : null}
          {scene.items.map((it, i) => (
            <div key={i} style={{ fontSize: 56, lineHeight: 1.7, opacity: fadeIn(t - 0.5 - i * 0.7), textAlign: "left" }}>
              <span style={{ color: C.b }}>・</span>
              {it}
            </div>
          ))}
        </div>
      );
    case "timeline": {
      const n = scene.items.length;
      const gap = 1100 / Math.max(1, n - 1);
      return (
        <svg width={W} height={860} opacity={o}>
          <line x1={310} y1={430} x2={1610} y2={430} stroke="#555" strokeWidth={4} />
          {scene.items.map(([year, label], i) => {
            const x = n === 1 ? 960 : 410 + i * gap;
            const k = fadeIn(t - 0.3 - i * 0.6);
            const up = i % 2 === 0;
            return (
              <g key={i} opacity={k}>
                <circle cx={x} cy={430} r={16} fill={C.a} />
                <text x={x} y={up ? 360 : 530} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={56} fill={C.a}>{year}</text>
                <text x={x} y={up ? 290 : 600} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={label.length > 14 ? 30 : 38} fill="#ddd">{label}</text>
              </g>
            );
          })}
        </svg>
      );
    }
    case "diagram":
      return (
        <div style={{ position: "absolute", left: 0, top: scene.name === "lean" ? 40 : 0, opacity: o }}>
          <Diagram name={scene.name} t={t} />
        </div>
      );
  }
  return null;
};

export const SceneLong: React.FC<LongProps> = ({ lines, starts, durs, voices, bgm, narration }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;

  // いまの文と、いま有効な画面・章
  let cur = 0;
  for (let i = 0; i < lines.length; i++) if (starts[i] - 0.15 <= t) cur = i;
  let sceneIdx = -1;
  let chapter = "";
  for (let i = 0; i <= cur; i++) {
    const s = (lines[i] as { scene?: Scene }).scene;
    if (s) {
      sceneIdx = i;
      if (s.type === "chapter") chapter = `第${s.no}章　${s.title}`;
    }
  }
  const scene = sceneIdx >= 0 ? ((lines[sceneIdx] as { scene?: Scene }).scene as Scene) : null;
  const st = sceneIdx >= 0 ? t - (starts[sceneIdx] - 0.15) : t;
  const line = lines[cur];
  const lt = t - (starts[cur] - 0.15);

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {scene ? <SceneView key={sceneIdx} scene={scene} t={st} /> : null}

      {chapter && scene?.type !== "chapter" ? (
        <div style={{ position: "absolute", left: 60, top: 40, fontFamily: serif, fontWeight: 700, fontSize: 34, color: "#8a8a8a" }}>{chapter}</div>
      ) : null}

      {/* 字幕 */}
      <div
        style={{
          position: "absolute",
          left: 160,
          width: W - 320,
          top: 880,
          height: 160,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: serif,
          fontWeight: 700,
          fontSize: 50,
          lineHeight: 1.45,
          color: C.white,
          textAlign: "center",
          opacity: ease(lt / 0.2),
        }}
      >
        {line?.text}
      </div>

      {voices.map((v, i) =>
        v ? (
          <Sequence key={i} from={Math.round(starts[i] * fps)} durationInFrames={Math.ceil((durs[i] + 0.3) * fps)}>
            <Audio src={staticFile(v)} />
          </Sequence>
        ) : null,
      )}
      {narration ? <Audio src={staticFile(narration)} /> : null}
      {bgm ? (
        <Audio
          src={staticFile(`bgm/${bgm}`)}
          volume={(f) =>
            interpolate(f, [0, 60, durationInFrames - 90, durationInFrames], [0, BGM_VOLUME, BGM_VOLUME, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
          loop
        />
      ) : null}
    </AbsoluteFill>
  );
};
