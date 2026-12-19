import React from "react";
import { AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Mark, StorySlide } from "./episodes";
import { motion } from "./StoryPage";
import { fontFamily } from "./theme";

// 2ch スカッと風（縦型 1080×1920）：上に黒い帯＋金色のタイトル。その下いっぱいに場面。
// カットの頭でパンチイン、字幕は色文字＋白フチ＋黒フチでポンと出る。人物は白フチで大きく。
// fx（集中線・放射・どんより・キラキラ）と marks（怒りマーク・汗など）はコードで描く。
export const HEAD_S = 210;
const V2_CAP = 118;
const W = 1080;
const H = 1920 - HEAD_S;

const CAP: Record<string, string> = { red: "#e8121e", blue: "#1a4fd6", green: "#12872c", orange: "#f07800", black: "#222222", navy: "#1d3aa6", pink: "#e2307c" };
// head: "two"（2 行の帯）のときの帯の高さ。参考動画（2ch おもしろ料理店）に合わせて画面の約 18%
export const HEAD_TWO = 340;
// v2 で動きの計算に使う「30fps 換算のフレーム」（60fps で書き出しても動きの速さは変わらない）
const F30 = 30;

const pop = (f: number, n = 6) => {
  if (f < 0) return 0;
  const p = Math.min(1, f / n);
  return p < 0.65 ? (p / 0.65) * 1.2 : 1.2 - ((p - 0.65) / 0.35) * 0.2;
};

// ---------- fx（背景の上・人物の下） ----------
const Rays: React.FC<{ frame: number; colors: [string, string]; edge: string; n?: number }> = ({ frame, colors, edge, n = 24 }) => {
  const cx = W / 2;
  const cy = H * 0.42;
  const R = 2200;
  const rot = frame * 0.6;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="rayEdge" cx="50%" cy="42%" r="75%">
          <stop offset="45%" stopColor={edge} stopOpacity={0} />
          <stop offset="100%" stopColor={edge} stopOpacity={0.85} />
        </radialGradient>
      </defs>
      <rect width={W} height={H} fill={colors[1]} />
      <g transform={`rotate(${rot} ${cx} ${cy})`}>
        {Array.from({ length: n }).map((_, i) => {
          const a0 = (i / n) * Math.PI * 2;
          const a1 = ((i + 0.5) / n) * Math.PI * 2;
          return <polygon key={i} points={`${cx},${cy} ${cx + R * Math.cos(a0)},${cy + R * Math.sin(a0)} ${cx + R * Math.cos(a1)},${cy + R * Math.sin(a1)}`} fill={colors[0]} />;
        })}
      </g>
      <rect width={W} height={H} fill="url(#rayEdge)" />
    </svg>
  );
};

const Shuchu: React.FC<{ frame: number; color: string }> = ({ frame, color }) => {
  const seed = Math.floor(frame / 2);
  const cx = W / 2;
  const cy = H * 0.45;
  const lines = Array.from({ length: 96 }).map((_, i) => {
    const a = (i / 96) * Math.PI * 2 + (random(`a${seed}-${i}`) - 0.5) * 0.05;
    const r0 = 430 + random(`r${seed}-${i}`) * 260; // 中心の抜け（楕円っぽく）
    const wid = 0.006 + random(`w${seed}-${i}`) * 0.014;
    const R = 1500;
    const ex = 1.0;
    const ey = 1.35;
    return `${cx + r0 * ex * Math.cos(a)},${cy + r0 * ey * Math.sin(a)} ${cx + R * Math.cos(a - wid)},${cy + R * Math.sin(a - wid)} ${cx + R * Math.cos(a + wid)},${cy + R * Math.sin(a + wid)}`;
  });
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {lines.map((p, i) => (
        <polygon key={i} points={p} fill={color} opacity={0.85} />
      ))}
    </svg>
  );
};

const Gloom: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#1c1440" stopOpacity={0.88} />
        <stop offset="100%" stopColor="#3b2a6e" stopOpacity={0.7} />
      </linearGradient>
    </defs>
    <rect width={W} height={H} fill="url(#gl)" />
    {Array.from({ length: 22 }).map((_, i) => {
      const x = random(`gx${i}`) * W;
      const len = 260 + random(`gl${i}`) * 420;
      const y = ((frame * (14 + random(`gs${i}`) * 10) + random(`gy${i}`) * H * 1.5) % (H + len)) - len;
      return <rect key={i} x={x} y={y} width={3 + random(`gw${i}`) * 4} height={len} fill="#a99be0" opacity={0.45} />;
    })}
  </svg>
);

const star = (x: number, y: number, r: number) => {
  const k = r * 0.22;
  return `M${x},${y - r} Q${x + k},${y - k} ${x + r},${y} Q${x + k},${y + k} ${x},${y + r} Q${x - k},${y + k} ${x - r},${y} Q${x - k},${y - k} ${x},${y - r}Z`;
};

const Sparkle: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <radialGradient id="sp" cx="50%" cy="40%" r="80%">
        <stop offset="0%" stopColor="#fffdf6" stopOpacity={0.92} />
        <stop offset="100%" stopColor="#ffc6dc" stopOpacity={0.9} />
      </radialGradient>
    </defs>
    <rect width={W} height={H} fill="url(#sp)" />
    {Array.from({ length: 12 }).map((_, i) => {
      const tw = 0.5 + 0.5 * Math.sin(frame * 0.35 + i * 1.7);
      return <path key={i} d={star(random(`sx${i}`) * W, random(`sy${i}`) * H * 0.85, 18 + random(`sr${i}`) * 34 * tw)} fill="#ffffff" opacity={0.6 + 0.4 * tw} />;
    })}
  </svg>
);

// 赤い渦（同心円が外へ流れる。怒りの頂点）／青い渦（ショック）
const Spiral: React.FC<{ frame: number; blue?: boolean }> = ({ frame, blue }) => {
  const c = blue ? ["#1d3f9e", "#3f74e8"] : ["#b5000f", "#e8121e"];
  const n = 14;
  const step = 110;
  const off = (frame * 4) % (step * 2);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <rect width={W} height={H} fill={c[0]} />
      {Array.from({ length: n }).map((_, i) => {
        const r = (n - i) * step * 2 - off;
        return r > 0 ? <circle key={i} cx={W / 2} cy={H * 0.42} r={r} fill="none" stroke={c[1]} strokeWidth={step * 0.8} /> : null;
      })}
      {Array.from({ length: 60 }).map((_, i) => {
        const a = (i / 60) * Math.PI * 2 + frame * 0.01;
        const r0 = 330 + random(`sp${i}`) * 80;
        return <line key={`l${i}`} x1={W / 2 + Math.cos(a) * r0} y1={H * 0.42 + Math.sin(a) * r0} x2={W / 2 + Math.cos(a) * 1500} y2={H * 0.42 + Math.sin(a) * 1500} stroke="#ffffff" strokeOpacity={0.18} strokeWidth={4 + random(`sw${i}`) * 6} />;
      })}
    </svg>
  );
};

const Fx: React.FC<{ fx: StorySlide["fx"]; color?: string; frame: number }> = ({ fx, color, frame }) => {
  if (fx === "shuchu") return <Shuchu frame={frame} color={color ?? "#ffffff"} />;
  if (fx === "burstRed") return <Rays frame={frame} colors={["#e60012", "#ff5a3c"]} edge="#5a0000" />;
  if (fx === "burstYellow") return <Rays frame={frame} colors={["#ffd400", "#ffae00"]} edge="#c05a00" />;
  if (fx === "gloom") return <Gloom frame={frame} />;
  if (fx === "sparkle") return <Sparkle frame={frame} />;
  if (fx === "spiral" || fx === "spiralBlue") return <Spiral frame={frame} blue={fx === "spiralBlue"} />;
  return null;
};

// ---------- marks（人物の上） ----------
const MarkView: React.FC<{ m: Mark; frame: number; fps: number; ready?: boolean; head?: number }> = ({ m, frame, fps, ready, head = HEAD_S }) => {
  // ready（v2 の最初のカット）：0 フレーム目から出来上がった状態で見せる
  const f = frame - fps * (m.at ?? 0) + (ready && !m.at ? 12 : 0);
  if (f < 0) return null;
  let s = pop(f);
  const z = m.size;
  let inner: React.ReactNode = null;
  if (m.type === "anger") {
    if (f > 6) s *= Math.floor(f / 8) % 2 === 0 ? 1 : 1.15;
    // 💢：4 つの角を向かい合わせた太い曲線
    const arc = (r: number) => (
      <path
        d="M -12 -44 Q -14 -14 -44 -12"
        transform={`rotate(${r})`}
        fill="none"
        stroke="#e8121e"
        strokeWidth={13}
        strokeLinecap="round"
      />
    );
    inner = (
      <g transform={`scale(${z / 100})`}>
        <g stroke="#ffffff" strokeWidth={26} fill="none" strokeLinecap="round">
          {[0, 90, 180, 270].map((r) => (
            <path key={r} d="M -12 -44 Q -14 -14 -44 -12" transform={`rotate(${r})`} />
          ))}
        </g>
        {[0, 90, 180, 270].map((r) => (
          <React.Fragment key={r}>{arc(r)}</React.Fragment>
        ))}
      </g>
    );
  } else if (m.type === "sweat") {
    const drop = (dx: number, dy: number, k: number, i: number) => {
      const fall = ((f + i * 9) % 30) * 1.6;
      return (
        <path
          key={i}
          d="M0,-40 C 18,-10 26,8 26,20 A 26 26 0 0 1 -26 20 C -26,8 -18,-10 0,-40Z"
          transform={`translate(${dx}, ${dy + fall}) scale(${k})`}
          fill="#7fd0ff"
          stroke="#ffffff"
          strokeWidth={6}
        />
      );
    };
    inner = <g transform={`scale(${z / 100})`}>{[drop(0, 0, 1, 0), drop(-55, 50, 0.65, 1), drop(48, 70, 0.55, 2)]}</g>;
  } else if (m.type === "shock") {
    inner = (
      <g transform={`scale(${z / 100})`}>
        {[-50, -25, 0, 25, 50].map((a, i) => (
          <polyline
            key={i}
            points="0,-20 12,-50 -6,-70 10,-105"
            transform={`rotate(${a})`}
            fill="none"
            stroke="#1b1b1b"
            strokeWidth={16}
            strokeLinejoin="round"
          />
        ))}
        {[-50, -25, 0, 25, 50].map((a, i) => (
          <polyline key={`y${i}`} points="0,-20 12,-50 -6,-70 10,-105" transform={`rotate(${a})`} fill="none" stroke="#ffd400" strokeWidth={8} strokeLinejoin="round" />
        ))}
      </g>
    );
  } else if (m.type === "exclaim" || m.type === "question") {
    inner = (
      <text
        x={0}
        y={z * 0.36}
        textAnchor="middle"
        fontFamily={fontFamily}
        fontWeight={900}
        fontSize={z}
        fill="#ffd400"
        stroke="#1b1b1b"
        strokeWidth={z * 0.1}
        paintOrder="stroke fill"
        transform={`rotate(${m.type === "exclaim" ? 10 : -10})`}
      >
        {m.type === "exclaim" ? "！" : "？"}
      </text>
    );
  } else if (m.type === "zigzag") {
    // 怒りの稲妻（赤い折れ線を 3 本、頭のまわりで点滅）
    const bolt = (dx: number, dy: number, a: number, i: number) => {
      const on = Math.floor((f + i * 3) / 5) % 2 === 0 ? 1 : 0.75;
      return (
        <g key={i} transform={`translate(${dx}, ${dy}) rotate(${a}) scale(${on})`}>
          <polyline points="0,0 22,-30 6,-36 30,-78" fill="none" stroke="#ffffff" strokeWidth={26} strokeLinejoin="miter" strokeLinecap="round" />
          <polyline points="0,0 22,-30 6,-36 30,-78" fill="none" stroke="#e8121e" strokeWidth={13} strokeLinejoin="miter" strokeLinecap="round" />
        </g>
      );
    };
    inner = <g transform={`scale(${z / 100})`}>{[bolt(-130, 20, -35, 0), bolt(0, -40, 0, 1), bolt(130, 20, 35, 2)]}</g>;
  } else if (m.type === "wavy") {
    // 震え線（青い波線を左右に 2 本ずつ）
    const wv = (dx: number, i: number) => {
      const ph = f * 0.9 + i;
      let d = `M ${dx} -160`;
      for (let k = 1; k <= 16; k++) d += ` L ${dx + Math.sin(ph + k * 1.3) * 14} ${-160 + k * 20}`;
      return (
        <g key={i}>
          <path d={d} fill="none" stroke="#ffffff" strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
          <path d={d} fill="none" stroke="#2f6fe0" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
        </g>
      );
    };
    inner = <g transform={`scale(${z / 100})`}>{[wv(-260, 0), wv(-215, 1), wv(215, 2), wv(260, 3)]}</g>;
    s = 1;
  } else if (m.type === "spike") {
    // ギザギザの衝撃（黄色の王冠形）
    const pts = Array.from({ length: 9 }).map((_, i) => `${-90 + i * 22.5},${i % 2 === 0 ? 0 : -70 - (i % 4 === 1 ? 20 : 0)}`).join(" ");
    inner = (
      <g transform={`scale(${z / 100}) rotate(${m.rot ?? -15})`}>
        <polygon points={`${pts} 90,30 -90,30`} fill="#ffd400" stroke="#1b1b1b" strokeWidth={10} strokeLinejoin="round" />
      </g>
    );
  } else if (m.type === "sparkle") {
    inner = (
      <g>
        {[
          [0, 0, 1],
          [-z * 0.9, z * 0.6, 0.6],
          [z * 0.8, z * 0.8, 0.5],
          [z * 0.5, -z * 0.7, 0.45],
        ].map(([x, y, k], i) => {
          const tw = 0.6 + 0.4 * Math.sin(f * 0.4 + i * 1.9);
          return <path key={i} d={star(x, y, (z / 2) * k * tw)} fill="#ffe14a" stroke="#ffffff" strokeWidth={5} />;
        })}
      </g>
    );
  } else if (m.type === "blush") {
    // 赤面：ほっぺのピンクの楕円＋斜線（左右 2 つ）。size はほっぺの間隔
    const cheek = (cx: number, k: number) => (
      <g key={k} transform={`translate(${cx}, 0)`}>
        <ellipse rx={z * 0.32} ry={z * 0.18} fill="#ff6f91" opacity={0.55} />
        {[-1, 0, 1].map((j) => (
          <line key={j} x1={j * z * 0.13 - z * 0.05} y1={z * 0.1} x2={j * z * 0.13 + z * 0.05} y2={-z * 0.1} stroke="#e8365d" strokeWidth={z * 0.04} strokeLinecap="round" />
        ))}
      </g>
    );
    inner = <g opacity={Math.min(1, f / 6)}>{[cheek(-z / 2, 0), cheek(z / 2, 1)]}</g>;
    s = 1;
  } else if (m.type === "heart") {
    // ハート（2 つ、ふわっと上がる）
    const hp = (dx: number, dy: number, k: number, i: number) => (
      <path
        key={i}
        d="M0,30 C -60,-10 -40,-60 0,-30 C 40,-60 60,-10 0,30Z"
        transform={`translate(${dx}, ${dy - Math.min(20, f * 0.8) + Math.sin((f + i * 7) * 0.2) * 4}) scale(${k})`}
        fill="#ff4f8b"
        stroke="#ffffff"
        strokeWidth={7}
      />
    );
    inner = <g transform={`scale(${z / 100})`}>{[hp(0, 0, 1, 0), hp(70, -60, 0.6, 1)]}</g>;
  } else if (m.type === "word") {
    // 書き文字（「ハッ！」「ドキッ」など）：黄色＋黒フチ、少し傾ける
    inner = (
      <text
        x={0}
        y={z * 0.36}
        textAnchor="middle"
        fontFamily={fontFamily}
        fontWeight={900}
        fontSize={z}
        fill={m.color ?? "#ffd400"}
        stroke="#1b1b1b"
        strokeWidth={z * 0.12}
        paintOrder="stroke fill"
        strokeLinejoin="round"
        transform={`rotate(${m.rot ?? -8})`}
      >
        {m.text ?? ""}
      </text>
    );
  } else if (m.type === "accent") {
    // 頭の左右斜め上の黄色い強調線 3 本ずつ。0.2 秒ごとに伸び縮み
    const k = Math.floor(f / 6) % 2 === 0 ? 1 : 0.72;
    const side = (dir: number) =>
      [-28, 0, 28].map((a, i) => (
        <line key={`${dir}${i}`} x1={0} y1={-z * 0.35} x2={0} y2={-z * 0.35 - z * 0.5 * k} transform={`rotate(${dir * (40 + a)})`} stroke="#ffd400" strokeWidth={z * 0.09} strokeLinecap="round" />
      ));
    inner = (
      <g>
        <g stroke="#1b1b1b">{side(-1)}{side(1)}</g>
      </g>
    );
    s = 1;
  } else if (m.type === "gloomLines") {
    inner = (
      <g transform={`scale(${z / 100})`}>
        {[-60, -20, 20, 60].map((x, i) => (
          <path
            key={i}
            d={`M ${x} -70 q 12 18 0 36 q -12 18 0 36 q 12 18 0 36 q -12 18 0 36`}
            transform={`translate(0, ${Math.sin((f + i * 5) * 0.25) * 4})`}
            fill="none"
            stroke="#6a3fb5"
            strokeWidth={8}
            strokeLinecap="round"
            opacity={0.9}
          />
        ))}
      </g>
    );
  }
  return (
    <g transform={`translate(${m.x}, ${m.y - head}) scale(${s})`} style={{ filter: "drop-shadow(0 4px 6px rgba(0,0,0,0.3))" }}>
      {inner}
    </g>
  );
};

const OUTLINE = [
  "drop-shadow(5px 0 0 #fff)",
  "drop-shadow(-5px 0 0 #fff)",
  "drop-shadow(0 5px 0 #fff)",
  "drop-shadow(0 -5px 0 #fff)",
  "drop-shadow(0 10px 14px rgba(0,0,0,0.28))",
].join(" ");

// 2 行の帯：1 行目＝シリーズ名（金）、2 行目＝話の題（白＋黒フチ＋黄色の光）
export const SukattoTitle2: React.FC<{ series: string; text: string }> = ({ series, text }) => {
  const s1 = Math.min(128, Math.floor(980 / Math.max(1, series.length)));
  const s2 = Math.min(112, Math.floor(960 / Math.max(1, text.length)));
  const gold: React.CSSProperties = {
    background: "linear-gradient(180deg, #fffbd0 0%, #ffe46a 30%, #f5c518 55%, #b8860b 100%)",
    WebkitBackgroundClip: "text",
    backgroundClip: "text",
    color: "transparent",
  };
  const line = (t: string, size: number, top: number, fill: React.CSSProperties) => (
    <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily, fontWeight: 900, fontSize: size, letterSpacing: "0.06em", lineHeight: 1 }}>
      <div style={{ position: "absolute", inset: 0, color: "transparent", WebkitTextStroke: `${size * 0.2}px #2a1503`, filter: "drop-shadow(0 0 14px rgba(255,200,60,0.75))" }}>{t}</div>
      <div style={{ position: "relative", ...fill }}>{t}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: HEAD_TWO, background: "#000", zIndex: 10 }}>
      {line(series, s1, 40, gold)}
      {line(text, s2, 40 + s1 + 34, { color: "#ffffff" })}
    </div>
  );
};

// 1 行の帯（参考：ジワっと）：題だけを金文字で。フチは細め・字間ふつうで潰れないように。seriesLabel は左上に小さく
export const HEAD_ONE = 300;
export const SukattoTitle1: React.FC<{ text: string; label?: string }> = ({ text, label }) => {
  // 上 150px は Shorts の UI がかぶるので、題は y 150〜280 に置く（参考：題 約 80px・y 160〜252）
  const size = Math.min(140, Math.floor(1020 / Math.max(1, text.length)));  // 2026-12-11 字幕と同じくらいの大きさに
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: HEAD_ONE, background: "#000", zIndex: 10 }}>
      {label ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 88, textAlign: "center" }}>
          <span style={{ fontFamily, fontWeight: 700, fontSize: 34, lineHeight: 1, color: "#fff", background: "#c8102e", padding: "5px 16px 7px", borderRadius: 8, letterSpacing: "0.06em" }}>{label}</span>
        </div>
      ) : null}
      <div style={{ position: "absolute", left: 0, right: 0, top: 142, height: 154, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "relative", fontFamily, fontWeight: 900, fontSize: size, letterSpacing: "0.02em", lineHeight: 1.05, whiteSpace: "nowrap" }}>
          <div style={{ position: "absolute", inset: 0, color: "#3a1f00", WebkitTextStroke: `${Math.round(size * 0.12)}px #3a1f00`, filter: "drop-shadow(0 0 10px rgba(255,190,40,0.55))" }}>{text}</div>
          <div style={{ position: "relative", background: "linear-gradient(180deg, #fffbe0 0%, #ffe36a 35%, #f2b705 62%, #c98a00 100%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
        </div>
      </div>
    </div>
  );
};

export const SukattoTitle: React.FC<{ text: string }> = ({ text }) => {
  const size = Math.min(120, Math.floor(900 / Math.max(1, text.length)));
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: 0,
        height: HEAD_S,
        background: "#000",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 10,
      }}
    >
      <div style={{ position: "relative", fontFamily, fontWeight: 900, fontSize: size, letterSpacing: "0.08em", lineHeight: 1 }}>
        <div style={{ position: "absolute", inset: 0, color: "transparent", WebkitTextStroke: `${size * 0.16}px #3a1f05`, filter: "drop-shadow(0 0 12px rgba(255,200,60,0.55))" }}>{text}</div>
        <div
          style={{
            position: "relative",
            background: "linear-gradient(180deg, #fffbd0 0%, #ffe46a 30%, #f5c518 55%, #b8860b 100%)",
            WebkitBackgroundClip: "text",
            backgroundClip: "text",
            color: "transparent",
          }}
        >
          {text}
        </div>
      </div>
    </div>
  );
};

// v2 のカメラ：ケンバーンズ（カットごとに向きを変える）。2.3 秒より長いカットは途中で 1 回寄り直す（約 2 秒ごとに画が変わる）
const ZOOMS = ["in", "left", "out", "right"] as const;
const kenBurns = (slide: StorySlide, index: number, frame: number, dur: number, first: boolean) => {
  const dir = slide.zoom ?? ZOOMS[index % ZOOMS.length];
  const beat = dur > 69 ? Math.round(dur / 2) : dur; // 途中の寄り直し
  const seg = frame < beat ? 0 : 1;
  const f0 = seg === 0 ? frame : frame - beat;
  const len = seg === 0 ? beat : dur - beat;
  const t = Math.min(1, f0 / Math.max(1, len));
  const base = seg === 0 ? 1.0 : 1.07; // 寄り直しは一段寄る
  let scale = dir === "out" ? base + 0.1 - 0.1 * t : base + 0.1 * t;
  let x = dir === "left" ? 30 - 60 * t : dir === "right" ? -30 + 60 * t : 0;
  if (seg === 1) x = -x;
  // カット頭のパンチ（最初のカットの 0 フレーム目は止まった完成画面にするので無し）
  const pf = f0;
  if (!(first && seg === 0) && pf < 5) scale *= 1 + 0.07 * (1 - pf / 5) ** 2;
  return { scale, x };
};

// jiwatto カメラ（docs/camera-spec-jiwatto.md）：ハードカット（パンチなし）、1 カット 1 回の等速ズーム、2 人はパン、怒りは画面ごと揺らす。
// 拡大は人物の元画像の画素（srcW）を超えない（ぼやけ防止）
const ZMAX_PX = 1.15; // 元画像に対して許す拡大率
const jiwatto = (slide: StorySlide, index: number, frame: number, dur: number) => {
  const chars = (slide.layers ?? []).filter((l) => l.char !== false && l.srcW);
  const room = chars.length ? Math.min(...chars.map((l) => (ZMAX_PX * (l.srcW as number)) / l.w)) : 1.6;
  const zmax = Math.max(1, Math.min(1.6, room));
  const t = Math.min(1, frame / Math.max(1, dur));
  const shot = slide.shot ?? (index === 0 ? "hook" : slide.camera === "shake" ? "anger" : "bust");
  // 場面の1枚絵：z＝[はじめ, おわり] の倍率で、focus の点に向かって寄る（2026-12-11）
  const z = (slide as { z?: [number, number] }).z;
  if (z && shot !== "anger") {
    const tt = Math.min(1, frame / Math.max(1, dur));
    const e = 1 - (1 - tt) ** 2;
    return { scale: Math.max(1, Math.min(2.2, z[0] + (z[1] - z[0]) * e)), x: 0, y: 0, rot: 0 };
  }
  const lin = (a: number, b: number) => Math.min(zmax, a + (b - a) * t);
  let scale = 1, x = 0, y = 0, rot = 0;
  const sec = frame / F30;
  if (shot === "hook") scale = Math.min(zmax, 1.55, 1 + 0.25 * sec);
  else if (shot === "bust") scale = lin(1.0, 1.12);
  else if (shot === "face") scale = lin(1.0, 1.22);
  else if (shot === "anger") {
    scale = lin(1.0, 1.1);
    const ph = (frame / F30 / 0.15) * Math.PI * 2;
    const k = Math.max(0.35, 1 - frame / 24);
    x = 24 * Math.sin(ph) * k;
    y = 10 * Math.cos(ph * 1.3) * k;
    rot = 3 * Math.sin(ph + 1) * k;
  } else if (shot === "panR" || shot === "panL") {
    scale = Math.min(zmax, 1.18);
    const slack = (W * (scale - 1)) / 2;
    x = (shot === "panR" ? 1 - 2 * t : -1 + 2 * t) * slack;
  }
  return { scale: Math.max(1, scale), x, y, rot };
};

export const SukattoPage: React.FC<{ slide: StorySlide; v2?: boolean; index?: number; head?: number; capMode?: "outline"; cam?: "jiwatto" }> = ({ slide, v2 = false, index = 0, head = HEAD_S, capMode, cam }) => {
  // 動きはすべて 30fps 換算のフレームで計算する（60fps で書き出しても速さは同じで、なめらかになる）
  const { fps: realFps, durationInFrames: realDur } = useVideoConfig();
  const frame = (useCurrentFrame() * F30) / realFps;
  const durationInFrames = (realDur * F30) / realFps;
  const fps = F30;
  void realFps;
  const first = v2 && index === 0;
  // パンチイン（1.12 → 1.0）→ ゆっくりズーム。v2 はケンバーンズ
  const jw = cam === "jiwatto" ? jiwatto(slide, index, frame, durationInFrames) : null;
  const kb = jw ? { scale: jw.scale, x: jw.x } : v2 ? kenBurns(slide, index, frame, durationInFrames, first) : null;
  const punch = kb ? kb.scale : frame < 6 ? 1.12 - 0.12 * (1 - (1 - frame / 6) ** 3) : 1 + 0.04 * ((frame - 6) / Math.max(1, durationInFrames - 6));
  const shake = !jw && slide.camera === "shake" && frame < 12 ? { x: Math.sin(frame * 2.7) * 14 * (1 - frame / 12), y: Math.cos(frame * 3.3) * 10 * (1 - frame / 12) } : { x: 0, y: 0 };
  if (kb) shake.x += kb.x;
  if (jw) shake.y += jw.y;

  const text = slide.text;
  const longest = Math.max(...text.split("\n").map((l) => l.length));
  // v2：字幕は大きく（最大 140px）、画面の上 20〜30% に置く
  // v2：字幕は大きさ固定（118px・1 行 8 字まで）。9 字以上の行があるときだけ縮む（台本側で行を分けること）
  const outline = v2 && capMode === "outline";
  // outline（参考動画の字幕）：白い文字＋話し手の色の太いフチ。大きさ固定 104px・1 行 9 字まで（10 字以上の行だけ縮む）
  const size = slide.textSize ?? (outline ? (longest <= 9 ? 104 : Math.floor(1000 / longest)) : v2 ? (longest <= 8 ? V2_CAP : Math.floor(1010 / Math.max(1, longest))) : Math.min(100, Math.floor(980 / Math.max(1, longest))));
  const capScale = first ? 1 : frame < 3 ? 0.7 + (frame / 3) * 0.38 : frame < 5 ? 1.08 - ((frame - 3) / 2) * 0.08 : 1;
  const lines = text.split("\n").length;
  const capTop = outline ? head + 34 : v2 ? Math.round(1920 * 0.25 - (size * 1.18 * lines) / 2) : HEAD_S + 30;
  // flash：カットの頭で白く光る（真相・気づきのカット）
  const flash = slide.flash ? Math.max(0, 1 - frame / 9) : 0;
  const capStyle: React.CSSProperties = {
    position: "absolute",
    inset: 0,
    fontFamily,
    fontWeight: 900,
    fontSize: size,
    lineHeight: 1.18,
    whiteSpace: "pre",
    textAlign: "center",
    paintOrder: "stroke fill",
  };

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ top: head, overflow: "hidden" }}>
        <div style={{ position: "absolute", inset: 0, transform: `translate(${shake.x}px, ${shake.y}px) scale(${punch}) rotate(${jw ? jw.rot : 0}deg)`, transformOrigin: (slide as { focus?: [number, number] }).focus ? `${(slide as { focus: [number, number] }).focus[0] * 100}% ${(slide as { focus: [number, number] }).focus[1] * 100}%` : "50% 45%", filter: slide.past ? "sepia(0.75) brightness(0.95)" : undefined }}>
          {slide.bg ? (
            <Img src={staticFile(`story/${slide.bg}`)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", objectPosition: (slide as { bgPos?: string }).bgPos ?? "50% 50%", filter: slide.bgBlur ? "blur(6px)" : undefined }} />
          ) : (
            <div style={{ position: "absolute", inset: 0, background: slide.bgColor ?? "#dfefff" }} />
          )}
          <Fx fx={slide.fx} color={slide.fxColor} frame={frame} />
          {(slide.layers ?? []).map((l, i) => {
            // v2 の最初のカット：0 フレーム目から人物が出そろった完成画面（出方のアニメなし）
            let f = frame - fps * (l.at ?? 0);
            if (first && !l.at) l = { ...l, enter: "none" };
            // v2：ぽよん（pop）は小さすぎるコマを飛ばし、6 割の大きさから出す（カットの頭が空っぽに見えないように）
            if (v2 && (l.enter ?? "pop") === "pop" && f >= 0) f += 4;
            return (
              <div key={i} style={{ position: "absolute", left: l.x - l.w / 2, top: l.y - head, width: l.w }}>
                <Img
                  src={staticFile(`story/${l.src}`)}
                  style={{
                    display: "block",
                    width: "100%",
                    transformOrigin: "50% 100%",
                    transform: `${motion(l, f)} ${l.flip ? "scaleX(-1)" : ""} rotate(${l.rot ?? 0}deg)`,
                    opacity: f >= 0 ? ((l.enter ?? "pop") === "fade" ? Math.min(1, f / 8) : 1) : 0,
                    filter: l.outline === false ? "drop-shadow(0 8px 12px rgba(0,0,0,0.25))" : OUTLINE,
                  }}
                />
              </div>
            );
          })}
          <svg width={W} height={H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
            {(slide.marks ?? []).map((m, i) => (
              <MarkView key={i} m={m} frame={frame} fps={fps} ready={first} head={head} />
            ))}
          </svg>
        </div>
      </AbsoluteFill>
      {flash > 0 ? <AbsoluteFill style={{ top: head, background: "#fff", opacity: flash }} /> : null}
      {/* 字幕：outline＝白フチ（外）→ 色フチ → 白い文字。それ以外＝黒フチ → 白フチ → 色文字 */}
      <div style={{ position: "absolute", left: 20, right: 20, top: capTop, height: size * 3.6, transform: `scale(${capScale})`, transformOrigin: "50% 30%" }}>
        {outline ? (
          <>
            <div style={{ ...capStyle, color: "#fff", WebkitTextStroke: `${Math.round(size * (cam ? 0.34 : 0.42))}px #ffffff`, filter: "drop-shadow(0 5px 6px rgba(0,0,0,0.45))" }}>{text}</div>
            <div style={{ ...capStyle, color: CAP[slide.cap ?? "navy"], WebkitTextStroke: `${Math.round(size * (cam ? 0.2 : 0.26))}px ${CAP[slide.cap ?? "navy"]}` }}>{text}</div>
            <div style={{ ...capStyle, color: "#fff" }}>{text}</div>
          </>
        ) : (
          <>
            <div style={{ ...capStyle, color: "#1b1b1b", WebkitTextStroke: `${Math.round(size * (v2 ? 0.38 : 0.34))}px #1b1b1b`, filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.35))" }}>{text}</div>
            <div style={{ ...capStyle, color: "#fff", WebkitTextStroke: `${Math.round(size * 0.22)}px #ffffff` }}>{text}</div>
            <div style={{ ...capStyle, color: CAP[slide.cap ?? "red"] }}>{text}</div>
          </>
        )}
      </div>
      {/* 話し手の名札（字幕の左上） */}
      {v2 && slide.who ? (
        <div style={{ position: "absolute", left: 36, top: capTop - 100, transform: `scale(${capScale})`, transformOrigin: "0% 100%", background: CAP[slide.cap ?? "red"], color: "#fff", fontFamily, fontWeight: 900, fontSize: 60, lineHeight: 1, padding: "10px 24px 12px", borderRadius: 16, border: "5px solid #fff", boxShadow: "0 4px 0 #1b1b1b, 0 6px 10px rgba(0,0,0,0.35)", letterSpacing: "0.04em" }}>
          {slide.who}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
