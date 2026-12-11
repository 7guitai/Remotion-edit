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
  | { type: "big"; main: string; sub?: string; revealLine?: number; delay?: number }
  | { type: "quote"; quote: string; who?: string }
  | { type: "tex"; tex: string; caption?: string; revealLine?: number }
  | { type: "list"; title?: string; items: string[] }
  | { type: "timeline"; items: [string, string][] }
  | { type: "diagram"; name: string }
  | { type: "flow"; title?: string; steps: string[]; loop?: boolean }
  | { type: "compare"; left: { title: string; items: string[] }; right: { title: string; items: string[] }; vs?: string };

const BGM_VOLUME = 0.05;
const W = 1920;
const H = 1080;
const ease = (x: number) => {
  const t = Math.min(1, Math.max(0, x));
  return t * t * (3 - 2 * t);
};
const fadeIn = (t: number, d = 0.5) => ease(t / d);

// 1文字ずつ浮かび上がる
const Stagger: React.FC<{ text: string; t: number; step?: number }> = ({ text, t, step = 0.04 }) => (
  <>
    {Array.from(text).map((ch, i) => {
      const k = ease((t - i * step) / 0.35);
      return (
        <span key={i} style={{ display: "inline-block", opacity: k, transform: `translateY(${(1 - k) * 18}px)`, whiteSpace: "pre" }}>
          {ch}
        </span>
      );
    })}
  </>
);

// ゆっくり漂う光の粒と周辺減光（真っ黒の静止画面に見えないように）
const DUST = Array.from({ length: 46 }, (_, i) => {
  const r = (n: number) => {
    const x = Math.sin(i * 127.1 + n * 311.7) * 43758.5453;
    return x - Math.floor(x);
  };
  return { x: r(1) * W, y: r(2) * H, s: 1.5 + r(3) * 3, v: 4 + r(4) * 10, a: 0.05 + r(5) * 0.12, ph: r(6) * 6.28 };
});
const Ambient: React.FC<{ t: number }> = ({ t }) => (
  <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
    <defs>
      <radialGradient id="vig" cx="50%" cy="45%" r="75%">
        <stop offset="0%" stopColor="#141a24" />
        <stop offset="100%" stopColor="#000000" />
      </radialGradient>
    </defs>
    <rect width={W} height={H} fill="url(#vig)" />
    {DUST.map((d, i) => (
      <circle
        key={i}
        cx={(d.x + t * d.v) % W}
        cy={(d.y - t * d.v * 0.4 + H * 10) % H}
        r={d.s}
        fill="#d9c08a"
        opacity={d.a * (0.6 + 0.4 * Math.sin(t * 0.7 + d.ph))}
      />
    ))}
  </svg>
);

const Tex: React.FC<{ src: string; size: number }> = ({ src, size }) => (
  <span style={{ fontSize: size }} dangerouslySetInnerHTML={{ __html: katex.renderToString(src, { throwOnError: false }) }} />
);

// 読み上げている文に出てくる数字・「」の言葉（字幕の色付けと、画面の強調に使う）
const KEY_RE = /「[^」]{1,18}」|(?:約|およそ)?(?:[0-9０-９][0-9０-９,.]*(?:万|億|兆)?(?:年前|年|か月|ヶ月|カ月|月|日|週間|時間|行|ページ|人|%|％|桁|個|回|ドル|円|分|秒|倍|歳|問|種類|万個|兆個|億個|枚|本|点|件|語|文字)?)+(?:以上|以下|相当|ほど)?/g;
const keyTokens = (text: string) => (text.match(KEY_RE) ?? []).filter((k) => k.startsWith("「") || /[^0-9０-９,.]/.test(k) || k.replace(/[^0-9]/g, "").length >= 3);
const normJ = (x: string) => x.replace(/[\s　、。,・「」]/g, "");
// 今の文がこの文字を含むとき、文の頭で一度ふわっと光らせる（0〜1）
const hotness = (lineText: string, target: string, lt: number) => {
  const a = normJ(target);
  if (!a) return 0;
  const toks = keyTokens(target).map(normJ).filter(Boolean);
  const hit = normJ(lineText).includes(a) || toks.some((k) => normJ(lineText).includes(k));
  return hit ? ease(lt / 0.35) : 0;
};

// 字幕：数字と「」の言葉を金色にする
const SubText: React.FC<{ text: string }> = ({ text }) => {
  const parts: React.ReactNode[] = [];
  let last = 0;
  const toks = new Set(keyTokens(text));
  for (const m of text.matchAll(KEY_RE)) {
    if (!m[0] || !toks.has(m[0])) continue;
    const i = m.index ?? 0;
    if (i > last) parts.push(text.slice(last, i));
    parts.push(
      <span key={i} style={{ color: C.a }}>
        {m[0]}
      </span>,
    );
    last = i + m[0].length;
  }
  parts.push(text.slice(last));
  return <>{parts}</>;
};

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
            <rect x={360} y={90} width={1200} height={640} />
          </clipPath>
        </defs>
        <rect x={360} y={70} width={1200} height={680} rx={18} fill="#0d1117" stroke="#333" strokeWidth={3} />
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
        <text x={960} y={800} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={30} fill="#888">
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
          const ki = ease((t - [0.2, 1.4, 4.2][i]) / 1.4);
          const w = (Math.log10(v) / Math.log10(250000)) * 1000 * ki;
          const y = 200 + i * 200;
          return (
            <g key={label} opacity={Math.min(1, ki * 3)}>
              <text x={300} y={y - 20} fontFamily={serif} fontWeight={700} fontSize={44} fill="#ddd">{label}</text>
              <rect x={300} y={y} width={Math.max(8, w)} height={70} rx={10} fill={i === 2 ? C.a : C.b} />
              <text x={320 + Math.max(8, w)} y={y + 52} fontFamily={serif} fontWeight={700} fontSize={48} fill={i === 2 ? C.a : C.b}>{txt}</text>
            </g>
          );
        })}
        {[
          [1, "1"],
          [10, "10"],
          [100, "100"],
          [1000, "1000"],
          [10000, "1万"],
          [100000, "10万"],
        ].map(([v, lb]) => {
          const x = 300 + (Math.log10(v as number) / Math.log10(250000)) * 1000;
          return (
            <g key={lb as string} opacity={0.4 + 0.6 * k}>
              <line x1={x} y1={150} x2={x} y2={740} stroke="#444" strokeWidth={2} strokeDasharray="6 8" />
              <text x={x} y={775} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={30} fill="#999">{lb}</text>
            </g>
          );
        })}
        <text x={300} y={825} fontFamily={serif} fontWeight={700} fontSize={30} fill="#888">ページ数（目盛りが1つ進むごとに10倍）</text>
      </svg>
    );
  }
  return null;
};

// ---------- 画面 ----------
const SceneView: React.FC<{ scene: Scene; t: number; reveal?: number[]; mainAt?: number; lineText?: string; lt?: number; heads?: { title: number; title2: number; sub: number; labels?: number[] } }> = ({
  scene,
  t,
  reveal,
  mainAt = 0,
  lineText = "",
  lt = 99,
  heads = { title: 0, title2: -1, sub: 0 },
}) => {
  const o = fadeIn(t);
  const glow = (k: number) => (k > 0 ? `0 0 ${30 * k}px rgba(226,196,142,${0.7 * k})` : "none");
  switch (scene.type) {
    case "chapter":
      return (
        <div style={{ ...center, opacity: o }}>
          <div style={{ fontSize: 56, color: C.a, letterSpacing: "0.3em" }}>第{scene.no}章</div>
          <div style={{ width: 120 * ease(t / 0.8), height: 3, background: C.a, margin: "34px 0" }} />
          <div style={{ fontSize: 110 }}>
            <Stagger text={scene.title} t={t - 0.4} step={0.07} />
          </div>
        </div>
      );
    case "big":
      return (
        <div style={{ ...center, opacity: o }}>
          {t < mainAt + 0.2 && !scene.delay ? (
            <div style={{ position: "absolute", fontSize: 220, color: C.a, opacity: 0.35 * (1 - ease((t - mainAt) / 0.2)) * (0.7 + 0.3 * Math.sin(t * 3)) }}>？</div>
          ) : null}
          <div
            style={{
              fontSize: scene.main.length > 8 ? 130 : 190,
              color: C.a,
              textShadow: "0 0 40px rgba(226,196,142,0.35)",
              transform: `scale(${(t >= mainAt ? 1 + 0.12 * (1 - ease((t - mainAt) / 0.4)) : 1) * (1 + 0.04 * hotness(lineText, scene.main, lt) * (1 - ease((lt - 0.4) / 0.8)))})`,
            }}
          >
            <Stagger text={scene.main} t={t - mainAt} step={Math.min(0.06, 0.6 / Math.max(1, scene.main.length))} />
          </div>
          {scene.sub ? <div style={{ fontSize: 60, marginTop: 30, opacity: fadeIn(t - (scene.delay ? 0.3 : Math.max(mainAt + 0.4, heads.sub))), transform: `translateY(${(1 - ease((t - (scene.delay ? 0.3 : Math.max(mainAt + 0.4, heads.sub))) / 0.5)) * 16}px)` }}>{scene.sub}</div> : null}
        </div>
      );
    case "quote":
      return (
        <div style={{ ...center, opacity: o, padding: "0 220px", boxSizing: "border-box" }}>
          <div style={{ fontSize: 140, color: C.a, lineHeight: 0.6, transform: `scale(${0.6 + 0.4 * ease(t / 0.5)})` }}>“</div>
          <div style={{ fontSize: scene.quote.length > 40 ? 58 : 72, lineHeight: 1.5 }}>{scene.quote}</div>
          {scene.who ? <div style={{ fontSize: 44, color: C.b, marginTop: 40, opacity: fadeIn(t - 0.5), textShadow: glow(hotness(lineText, scene.who, lt)) }}>― {scene.who}</div> : null}
        </div>
      );
    case "tex":
      return (
        <div style={{ ...center, opacity: o }}>
          <div style={{ opacity: fadeIn(t - mainAt), transform: `scale(${0.92 + 0.08 * ease((t - mainAt) / 0.5)})` }}>
            <Tex src={scene.tex} size={96} />
          </div>
          {scene.caption ? <div style={{ fontSize: 54, marginTop: 50, color: "#ccc", opacity: fadeIn(t - Math.max(mainAt + 0.5, heads.sub)) }}>{scene.caption}</div> : null}
        </div>
      );
    case "list":
      return (
        <div style={{ ...center, alignItems: "flex-start", paddingLeft: 420, boxSizing: "border-box", opacity: o }}>
          {scene.title ? <div style={{ fontSize: 68, color: C.a, marginBottom: 40, opacity: fadeIn(t - heads.title) }}>{scene.title}</div> : null}
          {scene.items.map((it, i) => {
            const at = reveal?.[i] ?? 0.5 + i * 0.7;
            // いちばん新しく出た項目を明るく、前の項目は少し暗くする
            let active = -1;
            scene.items.forEach((_, j) => {
              if (t >= (reveal?.[j] ?? 0.5 + j * 0.7)) active = j;
            });
            const dim = reveal && i < active ? 0.55 : 1;
            return (
              <div key={i} style={{ fontSize: 56, lineHeight: 1.7, opacity: fadeIn(t - at) * dim, transform: `translateX(${(1 - ease((t - at) / 0.5)) * -60}px)`, textAlign: "left" }}>
                <span style={{ color: i === active && reveal ? C.a : C.b }}>{i === active && reveal ? "▶ " : "・"}</span>
                {it}
              </div>
            );
          })}
        </div>
      );
    case "timeline": {
      const n = scene.items.length;
      const gap = 1100 / Math.max(1, n - 1);
      return (
        <svg width={W} height={860} opacity={o}>
          <line x1={310} y1={430} x2={310 + 1300 * ease(t / 1.2)} y2={430} stroke="#555" strokeWidth={4} />
          {scene.items.map(([year, label], i) => {
            const x = n === 1 ? 960 : 410 + i * gap;
            const k = fadeIn(t - (reveal?.[i] ?? 0.3 + i * 0.6));
            const up = i % 2 === 0;
            const h = hotness(lineText, year, lt);
            return (
              <g key={i} opacity={k}>
                {h > 0 ? <circle cx={x} cy={430} r={16 + 22 * h} fill="none" stroke={C.a} strokeWidth={3} opacity={0.8 * h} /> : null}
                <circle cx={x} cy={430} r={16 + 6 * h} fill={C.a} />
                <text x={x} y={up ? 360 : 530} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={56 + 14 * h} fill={C.a} style={{ filter: h > 0 ? `drop-shadow(0 0 ${12 * h}px rgba(226,196,142,0.9))` : undefined }}>{year}</text>
                <text x={x} y={up ? 290 : 600} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={label.length > 14 ? 30 : 38} fill="#ddd" opacity={fadeIn(t - (heads.labels?.[i] ?? 0))}>{label}</text>
              </g>
            );
          })}
        </svg>
      );
    }
    case "flow": {
      const n = scene.steps.length;
      const bw = Math.min(n === 2 ? 600 : 500, (1700 - (n - 1) * 90) / n);
      const x0 = 960 - (n * bw + (n - 1) * 90) / 2;
      const y = 450;
      let active = -1;
      scene.steps.forEach((_, j) => {
        if (t >= (reveal?.[j] ?? 0.4 + j * 0.8)) active = j;
      });
      return (
        <div style={{ ...center, opacity: o }}>
          {scene.title ? <div style={{ position: "absolute", top: 170, fontSize: 68, color: C.a, opacity: fadeIn(t - heads.title) }}>{scene.title}</div> : null}
          <svg width={W} height={860} style={{ position: "absolute", left: 0, top: 0 }}>
            {scene.steps.map((st, i) => {
              const at = reveal?.[i] ?? 0.4 + i * 0.8;
              const k = ease((t - at) / 0.45);
              const x = x0 + i * (bw + 90);
              const on = i === active;
              return (
                <g key={i} opacity={k}>
                  {i > 0 ? (
                    <g>
                      <line x1={x - 80} y1={y} x2={x - 80 + 64 * k} y2={y} stroke={C.a} strokeWidth={5} />
                      <polygon points={`${x - 16},${y} ${x - 34},${y - 13} ${x - 34},${y + 13}`} fill={C.a} opacity={k} />
                    </g>
                  ) : null}
                  <rect x={x} y={y - 110 + (1 - k) * 30} width={bw} height={220} rx={20} fill={on ? "rgba(226,196,142,0.16)" : "rgba(255,255,255,0.04)"} stroke={on ? C.a : "#556"} strokeWidth={on ? 4 : 2} />
                  <foreignObject x={x + 14} y={y - 110 + (1 - k) * 30} width={bw - 28} height={220}>
                    <div style={{ height: 220, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: serif, fontWeight: 700, fontSize: bw < 420 ? 50 : 58, lineHeight: 1.3, color: on ? C.white : "#bbb", textAlign: "center", wordBreak: "auto-phrase" as React.CSSProperties["wordBreak"], textWrap: "balance" as React.CSSProperties["textWrap"] }} lang="ja">
                      {st}
                    </div>
                  </foreignObject>
                </g>
              );
            })}
            {scene.loop && n > 1 ? (
              <path
                d={`M ${x0 + (n - 1) * (bw + 90) + bw / 2} ${y + 120} C ${x0 + (n - 1) * (bw + 90) + bw / 2} ${y + 270}, ${x0 + bw / 2} ${y + 270}, ${x0 + bw / 2} ${y + 125}`}
                fill="none"
                stroke={C.b}
                strokeWidth={4}
                strokeDasharray="14 10"
                opacity={ease((t - (reveal?.[n - 1] ?? n * 0.8) - 0.6) / 0.5)}
                markerEnd="url(#arrB)"
              />
            ) : null}
            <defs>
              <marker id="arrB" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto">
                <path d="M0,0 L10,5 L0,10 z" fill={C.b} />
              </marker>
            </defs>
          </svg>
        </div>
      );
    }
    case "compare": {
      const col = (side: "l" | "r", data: { title: string; items: string[] }, color: string, left: number) => {
        const base = side === "l" ? 0 : scene.left.items.length;
        const headAt = side === "l" ? heads.title : heads.title2 >= 0 ? heads.title2 : (reveal?.[base] ?? 0.4 + base * 0.7) - 0.1;
        return (
          <div style={{ position: "absolute", left, top: 230, width: 700, opacity: fadeIn(t - headAt), transform: `translateY(${(1 - ease((t - headAt) / 0.5)) * 20}px)` }}>
            <div style={{ fontSize: 70, color, borderBottom: `3px solid ${color}`, paddingBottom: 14, marginBottom: 30, textAlign: "center" }}>{data.title}</div>
            {data.items.map((it, i) => {
              const at = reveal?.[base + i] ?? 0.5 + (base + i) * 0.7;
              return (
                <div key={i} style={{ fontSize: 54, lineHeight: 1.65, opacity: fadeIn(t - at), transform: `translateX(${(1 - ease((t - at) / 0.45)) * (side === "l" ? -40 : 40)}px)`, textAlign: "left", paddingLeft: 30 }}>
                  <span style={{ color }}>・</span>
                  {it}
                </div>
              );
            })}
          </div>
        );
      };
      return (
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 860, fontFamily: serif, fontWeight: 700, color: C.white, opacity: o }}>
          {col("l", scene.left, C.b, 160)}
          <div style={{ position: "absolute", left: 958, top: 240, width: 3, height: 420 * ease((t - 0.2) / 0.8), background: "linear-gradient(#555, rgba(85,85,85,0))" }} />
          {col("r", scene.right, C.a, 1060)}
        </div>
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
  // 箇条書きは、話す文に合わせて1行ずつ出す（画面の i 番目の項目 = 画面が始まってから i 番目の文）
  const reveal: number[] = [];
  let nextSc = lines.length;
  for (let i = sceneIdx + 1; i < lines.length; i++) if ((lines[i] as { scene?: Scene }).scene) { nextSc = i; break; }
  // その言葉が読まれた（文字の並びの半分以上が、画面の始まりからの文に出てきた）時刻。読まれなければ -1
  const spokenAt = (target: string | undefined, th = 0.5): number => {
    if (!target || sceneIdx < 0) return -1;
    const a = normJ(target).replace(/[（）()…・〜：:?？!！]/g, "");
    const bi = Array.from({ length: Math.max(0, a.length - 1) }, (_, i) => a.slice(i, i + 2));
    if (!bi.length) return -1;
    let acc = "";
    for (let j = sceneIdx; j < nextSc; j++) {
      acc += normJ(lines[j].text);
      if (bi.filter((x) => acc.includes(x)).length / bi.length >= th) return j === sceneIdx ? 0 : starts[j] - starts[sceneIdx] + 0.1;
    }
    return -1;
  };
  const heads: { title: number; title2: number; sub: number; labels?: number[] } = { title: 0, title2: -1, sub: 0 };
  const revealItems = scene?.type === "list" ? scene.items : scene?.type === "flow" ? scene.steps : scene?.type === "compare" ? [...scene.left.items, ...scene.right.items] : null;
  if (scene && revealItems) {
    let nextScene = lines.length;
    for (let i = sceneIdx + 1; i < lines.length; i++) if ((lines[i] as { scene?: Scene }).scene) { nextScene = i; break; }
    const span = nextScene - sceneIdx;
    revealItems.forEach((_, i) => {
      const li = sceneIdx + Math.floor((i * span) / revealItems.length);
      const said = spokenAt(revealItems[i]);
      const at = said >= 0 ? Math.max(0.3, said + 0.1) : i === 0 ? 0.3 : starts[li] - starts[sceneIdx] + 0.2;
      // 同じ文に複数の項目が当たるときは0.6秒ずつずらす
      reveal.push(i > 0 && at <= reveal[i - 1] + 0.6 ? reveal[i - 1] + 0.6 : at);
    });
  }
  // 見出し・サブ見出しも、読まれる前には出さない
  if (scene) {
    const tt = scene.type === "list" || scene.type === "flow" ? scene.title : scene.type === "compare" ? scene.left.title : undefined;
    const ta = spokenAt(tt);
    heads.title = ta > 0 ? ta : 0;
    if (scene.type === "compare") {
      const tb = spokenAt(scene.right.title);
      const firstR = reveal[scene.left.items.length] ?? 0;
      heads.title2 = tb > 0 ? Math.min(tb, firstR) : firstR - 0.1;
      if (reveal.length && reveal[0] < heads.title) heads.title = Math.max(0, reveal[0] - 0.1);
    }
    if ((scene.type === "list" || scene.type === "flow") && reveal.length && reveal[0] < heads.title) heads.title = Math.max(0, reveal[0] - 0.1);
    if (scene.type === "timeline") heads.labels = scene.items.map(([, lb], i) => Math.max(reveal[i] ?? 0, spokenAt(lb, 0.6)));
    const sb = scene.type === "big" ? scene.sub : scene.type === "tex" ? scene.caption : undefined;
    const sa = spokenAt(sb, 0.7);
    heads.sub = sa > 0 ? sa : 0;
  }
  // 答えを伏せる画面：その答えが読まれる文が始まるまで主役を出さない
  const rl = scene && (scene.type === "big" || scene.type === "tex") ? scene.revealLine : undefined;
  const mainAt = (rl !== undefined && rl > sceneIdx ? starts[rl] - starts[sceneIdx] - 0.15 : 0) + (scene && scene.type === "big" ? scene.delay ?? 0 : 0);
  // 年表：その年が読まれる文で点を出す（読まれない年は、前の点の0.6秒後）
  if (scene && scene.type === "timeline") {
    let nextScene = lines.length;
    for (let i = sceneIdx + 1; i < lines.length; i++) if ((lines[i] as { scene?: Scene }).scene) { nextScene = i; break; }
    let prev = 0.3 - 0.6;
    scene.items.forEach(([year]) => {
      const y4 = (year.match(/\d{4}/) ?? [year])[0];
      let at = -1;
      for (let j = sceneIdx; j < nextScene; j++) {
        if (lines[j].text.includes(y4) || (year.includes("歳") && lines[j].text.includes(year.replace(/ごろ$/, "")))) {
          at = j === sceneIdx ? 0.3 : starts[j] - starts[sceneIdx] + 0.2;
          break;
        }
      }
      if (at < 0 || at < prev) at = prev + 0.6;
      reveal.push(at);
      prev = at;
    });
  }
  // 直前の画面（クロスフェード用）
  let prevIdx = -1;
  for (let i = sceneIdx - 1; i >= 0; i--) if ((lines[i] as { scene?: Scene }).scene) { prevIdx = i; break; }
  const prevScene = prevIdx >= 0 && st < 0.4 ? ((lines[prevIdx] as { scene?: Scene }).scene as Scene) : null;
  const pst = prevIdx >= 0 ? t - (starts[prevIdx] - 0.15) : 0;
  // 画面ごとにゆっくり寄っていく（30秒で約4%）
  const push = (x: number) => `scale(${1 + 0.04 * Math.min(1, x / 30)})`;
  const line = lines[cur];
  const lt = t - (starts[cur] - 0.15);
  // 画面がしばらく変わらない文では、その文の数字・「」の言葉を下に小さく出す（画面にすでにある言葉は出さない）
  let callout = "";
  if (scene && cur !== sceneIdx && (scene.type === "big" || scene.type === "quote" || scene.type === "tex")) {
    const onScreen = normJ(JSON.stringify(scene));
    const tok = keyTokens(line?.text ?? "").find((k) => normJ(k).length >= 2 && !onScreen.includes(normJ(k)));
    if (tok && (scene.type !== "big" || t >= starts[sceneIdx] - 0.15 + 0.3 + mainAt + 0.6)) callout = tok;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      <Ambient t={t} />
      {prevScene ? (
        <AbsoluteFill style={{ opacity: 1 - ease(st / 0.35), transform: `${push(pst)} translateY(${-24 * ease(st / 0.35)}px)` }}>
          <SceneView key={`p${prevIdx}`} scene={prevScene} t={pst} />
        </AbsoluteFill>
      ) : null}
      {scene ? (
        <AbsoluteFill style={{ transform: push(st), transformOrigin: "50% 42%" }}>
          <SceneView key={sceneIdx} scene={scene} t={st - 0.3} reveal={reveal.length ? reveal : undefined} mainAt={mainAt} lineText={line?.text ?? ""} lt={lt} heads={heads} />
        </AbsoluteFill>
      ) : null}
      {callout ? (
        <div style={{ position: "absolute", left: 0, width: W, top: 705, display: "flex", justifyContent: "center", pointerEvents: "none" }}>
          <div
            style={{
              fontFamily: serif,
              fontWeight: 700,
              fontSize: 46,
              color: C.a,
              padding: "10px 34px",
              border: `2px solid ${C.a}`,
              borderRadius: 999,
              background: "rgba(20,26,36,0.85)",
              opacity: ease(lt / 0.25) * (1 - ease((lt - (durs[cur] ?? 3) - 0.1) / 0.2)),
              transform: `scale(${0.7 + 0.3 * ease(lt / 0.3) + 0.06 * Math.sin(Math.min(1, lt / 0.3) * Math.PI)})`,
              boxShadow: "0 0 24px rgba(226,196,142,0.35)",
            }}
          >
            {callout}
          </div>
        </div>
      ) : null}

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
          opacity: ease(lt / 0.25),
          transform: `translateY(${(1 - ease(lt / 0.25)) * 10}px)`,
          textShadow: "0 2px 12px rgba(0,0,0,0.9)",
          wordBreak: "auto-phrase" as React.CSSProperties["wordBreak"],
          textWrap: "balance" as React.CSSProperties["textWrap"],
          lineBreak: "strict",
        }}
        lang="ja"
      >
        <span>
          <SubText text={line?.text ?? ""} />
        </span>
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
