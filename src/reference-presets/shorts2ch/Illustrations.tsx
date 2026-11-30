import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily } from "../../theme";

// 中央枠用の自作イラスト（SVG 図形のみ。外部素材・参考動画の画像は使わない）。viewBox 960x690
const W = 960;
const H = 690;
const INK = "#3a2a1a";

const Txt: React.FC<{ x: number; y: number; size?: number; color?: string; children: React.ReactNode; anchor?: "start" | "middle" | "end" }> = ({
  x, y, size = 48, color = INK, children, anchor = "middle",
}) => (
  <text x={x} y={y} fontSize={size} fill={color} fontFamily={fontFamily} fontWeight={800} textAnchor={anchor}
    stroke="#fff" strokeWidth={size * 0.16} paintOrder="stroke">
    {children}
  </text>
);

// こんにゃく芋（ゴツゴツした茶色い芋）
const Imo: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <ellipse cx={0} cy={0} rx={150} ry={105} fill="#8a5a33" stroke={INK} strokeWidth={8} />
    {[[-70, -40, 26], [40, -55, 20], [85, 20, 24], [-30, 35, 18], [-95, 30, 16], [20, 5, 14]].map(([cx, cy, r], i) => (
      <circle key={i} cx={cx} cy={cy} r={r} fill="#a87445" stroke={INK} strokeWidth={5} />
    ))}
    <path d="M -10 -100 C -20 -150, 10 -170, 25 -140" stroke="#c0567a" strokeWidth={14} fill="none" strokeLinecap="round" />
  </g>
);

// こんにゃく（灰色の板・黒いつぶつぶ）
const Konnyaku: React.FC<{ x: number; y: number; s?: number; face?: boolean }> = ({ x, y, s = 1, face }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={-130} y={-90} width={260} height={180} rx={26} fill="#9c9a94" stroke={INK} strokeWidth={8} />
    {Array.from({ length: 22 }).map((_, i) => (
      <circle key={i} cx={-105 + ((i * 47) % 210)} cy={-65 + ((i * 31) % 130)} r={4} fill="#4a4844" />
    ))}
    {face ? (
      <g>
        <circle cx={-40} cy={-5} r={11} fill={INK} />
        <circle cx={40} cy={-5} r={11} fill={INK} />
        <path d="M -25 35 Q 0 55 25 35" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />
      </g>
    ) : null}
  </g>
);

const Person: React.FC<{ x: number; y: number; s?: number; shirt?: string; hair?: string; mood?: "smile" | "shock" | "think" | "happy"; bun?: boolean }> = ({
  x, y, s = 1, shirt = "#5a8fd8", hair = "#3a3a3a", mood = "smile", bun,
}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <path d="M -110 230 Q -110 110 0 110 Q 110 110 110 230 Z" fill={shirt} stroke={INK} strokeWidth={7} />
    <circle cx={0} cy={0} r={95} fill="#ffe0c2" stroke={INK} strokeWidth={7} />
    <path d={bun ? "M -95 -10 Q -90 -100 0 -100 Q 90 -100 95 -10 Q 60 -60 0 -60 Q -60 -60 -95 -10 Z" : "M -95 -5 Q -95 -98 0 -98 Q 95 -98 95 -5 Q 40 -55 -95 -5 Z"}
      fill={hair} />
    {bun ? <circle cx={0} cy={-110} r={34} fill={hair} /> : null}
    {mood === "shock" ? (
      <g>
        <circle cx={-35} cy={5} r={16} fill="#fff" stroke={INK} strokeWidth={5} />
        <circle cx={35} cy={5} r={16} fill="#fff" stroke={INK} strokeWidth={5} />
        <circle cx={-35} cy={5} r={5} fill={INK} />
        <circle cx={35} cy={5} r={5} fill={INK} />
        <ellipse cx={0} cy={50} rx={18} ry={24} fill="#7a2020" stroke={INK} strokeWidth={5} />
      </g>
    ) : (
      <g>
        {mood === "happy" ? (
          <>
            <path d="M -50 8 Q -35 -8 -20 8" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />
            <path d="M 20 8 Q 35 -8 50 8" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />
          </>
        ) : (
          <>
            <circle cx={-35} cy={5} r={9} fill={INK} />
            <circle cx={35} cy={5} r={9} fill={INK} />
          </>
        )}
        {mood === "think" ? (
          <path d="M -20 50 L 20 45" stroke={INK} strokeWidth={7} strokeLinecap="round" />
        ) : (
          <path d="M -28 40 Q 0 68 28 40" stroke={INK} strokeWidth={7} fill={mood === "happy" ? "#c0392b" : "none"} strokeLinecap="round" />
        )}
        <ellipse cx={-62} cy={35} rx={16} ry={10} fill="#ffb3a7" />
        <ellipse cx={62} cy={35} rx={16} ry={10} fill="#ffb3a7" />
      </g>
    )}
  </g>
);

const Sky: React.FC<{ top?: string; bottom?: string }> = ({ top = "#bfe3ff", bottom = "#f4fbff" }) => (
  <>
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={top} />
        <stop offset="1" stopColor={bottom} />
      </linearGradient>
    </defs>
    <rect width={W} height={H} fill="url(#sky)" />
  </>
);

const Steam: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) => (
  <g opacity={0.8}>
    {[0, 1, 2].map((i) => (
      <path key={i} d={`M ${x + (i - 1) * 70} ${y} q 25 -40 0 -80 q -25 -40 0 -80`} stroke="#fff" strokeWidth={14} fill="none"
        strokeLinecap="round" transform={`translate(0 ${-((t * 40 + i * 30) % 40)})`} />
    ))}
  </g>
);

const Scenes: Record<string, (t: number) => React.ReactNode> = {
  // 生の芋を持って口が痛そうな人
  "imo-ouch": () => (
    <>
      <Sky top="#ffe1e1" bottom="#fff6f6" />
      <Person x={300} y={330} s={1.25} shirt="#e2504c" mood="shock" />
      <Imo x={680} y={380} s={1.2} />
      {[0, 1, 2, 3, 4].map((i) => (
        <path key={i} d={`M ${440 + i * 8} ${300 + i * 22} l 40 -12`} stroke="#C81E1E" strokeWidth={8} strokeLinecap="round" />
      ))}
      <Txt x={300} y={110} size={64} color="#C81E1E">イタッ！</Txt>
      <Txt x={680} y={560} size={40}>生のこんにゃく芋</Txt>
    </>
  ),
  // 山あいの畑
  field: () => (
    <>
      <Sky />
      <path d="M 0 330 L 220 170 L 420 300 L 640 140 L 960 320 L 960 690 L 0 690 Z" fill="#9cc8a0" />
      <path d="M 0 420 Q 480 330 960 420 L 960 690 L 0 690 Z" fill="#6fa65a" />
      {Array.from({ length: 14 }).map((_, i) => {
        const x = 60 + (i % 7) * 140;
        const y = 470 + Math.floor(i / 7) * 110;
        return (
          <g key={i}>
            <rect x={x - 6} y={y - 90} width={12} height={90} fill="#7a8f52" />
            <ellipse cx={x} cy={y - 95} rx={60} ry={22} fill="#3f7d3a" stroke={INK} strokeWidth={3} />
          </g>
        );
      })}
    </>
  ),
  // 鍋で煮る（灰の水）
  pot: (t) => (
    <>
      <Sky top="#ffe9c8" bottom="#fff8ec" />
      <path d="M 300 560 L 660 560 L 620 640 L 340 640 Z" fill="#e8742e" />
      {[0, 1, 2].map((i) => (
        <path key={i} d={`M ${400 + i * 80} 600 q 20 -40 0 -70 q 30 20 30 60`} fill="#ffb02e" />
      ))}
      <path d="M 200 300 L 760 300 L 720 560 L 240 560 Z" fill="#2f2f2f" stroke={INK} strokeWidth={8} />
      <rect x={180} y={280} width={600} height={34} rx={14} fill="#444" stroke={INK} strokeWidth={6} />
      <ellipse cx={480} cy={300} rx={270} ry={26} fill="#cfcbbf" />
      <Konnyaku x={420} y={300} s={0.45} />
      <Konnyaku x={560} y={296} s={0.4} />
      <Steam x={480} y={240} t={t} />
      <Txt x={810} y={180} size={44}>灰の水</Txt>
    </>
  ),
  // なんで固まる？
  question: () => (
    <>
      <Sky top="#e9e3ff" bottom="#f8f6ff" />
      <Konnyaku x={360} y={400} s={1.4} face />
      <Txt x={700} y={420} size={320} color="#C81E1E">?</Txt>
    </>
  ),
  // おばあちゃん直伝
  grandma: () => (
    <>
      <Sky top="#fff0d6" bottom="#fffaf0" />
      <Person x={330} y={330} s={1.2} shirt="#7b5ea7" hair="#bdbdbd" bun mood="happy" />
      <Konnyaku x={690} y={420} s={1.05} face />
      <Txt x={690} y={210} size={56} color="#0B57D0">いつもの味</Txt>
    </>
  ),
  // 食物繊維がアルカリで網目に
  net: () => (
    <>
      <rect width={W} height={H} fill="#f1fbf3" />
      {[0, 1, 2, 3].map((i) => (
        <path key={i} d={`M 40 ${180 + i * 110} q 50 -40 100 0 t 100 0 t 100 0`} stroke="#0F7B3F" strokeWidth={10} fill="none" />
      ))}
      <Txt x={190} y={110} size={40} color="#0F7B3F">バラバラの食物繊維</Txt>
      <path d="M 400 345 L 520 345" stroke={INK} strokeWidth={14} />
      <path d="M 520 315 L 570 345 L 520 375 Z" fill={INK} />
      <Txt x={485} y={300} size={38}>アルカリ</Txt>
      {[0, 1, 2, 3].map((i) => (
        <path key={i} d={`M 600 ${180 + i * 110} q 50 -40 100 0 t 100 0 t 100 0`} stroke="#0F7B3F" strokeWidth={10} fill="none" />
      ))}
      {[0, 1, 2].map((r) =>
        [0, 1, 2, 3].map((c) => (
          <line key={`${r}${c}`} x1={640 + c * 80} y1={180 + r * 110} x2={640 + c * 80} y2={290 + r * 110} stroke="#2bb36b" strokeWidth={8} />
        )),
      )}
      <Txt x={760} y={620} size={44} color="#0F7B3F">網目 → ぷるぷる</Txt>
    </>
  ),
  // 畑で 2〜3 年育てる
  years: () => (
    <>
      <Sky />
      <rect y={470} width={W} height={220} fill="#9b6b43" />
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <Txt x={170 + i * 310} y={140} size={56}>{`${i + 1}年目`}</Txt>
          <Imo x={170 + i * 310} y={560} s={0.35 + i * 0.25} />
          <rect x={164 + i * 310} y={300 - i * 40} width={12} height={170 + i * 40} fill="#7a8f52" />
          <ellipse cx={170 + i * 310} cy={300 - i * 40} rx={50 + i * 25} ry={18 + i * 6} fill="#3f7d3a" stroke={INK} strokeWidth={3} />
        </g>
      ))}
    </>
  ),
  // 100g あたり 5kcal
  scale: () => (
    <>
      <Sky top="#fff4c9" bottom="#fffbea" />
      <rect x={300} y={430} width={360} height={140} rx={20} fill="#e9e9e9" stroke={INK} strokeWidth={8} />
      <rect x={250} y={400} width={460} height={40} rx={12} fill="#cfcfcf" stroke={INK} strokeWidth={7} />
      <rect x={400} y={470} width={160} height={70} rx={10} fill="#1e3a2a" />
      <text x={480} y={522} fontSize={46} fill="#7dff9b" textAnchor="middle" fontFamily="monospace" fontWeight={700}>100g</text>
      <Konnyaku x={480} y={320} s={0.8} />
      <Txt x={480} y={150} size={96} color="#C81E1E">5kcal</Txt>
    </>
  ),
  // おでん
  oden: (t) => (
    <>
      <Sky top="#ffe3c2" bottom="#fff6ea" />
      <path d="M 160 380 L 800 380 L 760 640 L 200 640 Z" fill="#c9a26a" stroke={INK} strokeWidth={8} />
      <ellipse cx={480} cy={380} rx={330} ry={40} fill="#e7b964" stroke={INK} strokeWidth={6} />
      <line x1={480} y1={110} x2={480} y2={400} stroke="#d9b98a" strokeWidth={14} strokeLinecap="round" />
      <path d="M 400 170 L 560 170 L 480 290 Z" fill="#8f8a80" stroke={INK} strokeWidth={7} />
      <circle cx={480} cy={330} r={40} fill="#fff" stroke={INK} strokeWidth={7} />
      <circle cx={480} cy={330} r={18} fill="#f5c542" />
      <ellipse cx={300} cy={370} rx={70} ry={30} fill="#f3e6c8" stroke={INK} strokeWidth={6} />
      <Steam x={660} y={330} t={t} />
      <Person x={180} y={250} s={0.6} mood="happy" />
    </>
  ),
  // 中国から伝わったとされる
  origin: () => (
    <>
      <rect width={W} height={H} fill="#d8efff" />
      <path d="M 40 160 Q 160 90 300 150 Q 360 260 260 360 Q 140 420 60 330 Z" fill="#b9d98c" stroke={INK} strokeWidth={6} />
      <path d="M 690 170 Q 760 130 800 200 Q 820 300 760 400 Q 700 470 640 450 Q 700 330 690 170 Z" fill="#b9d98c" stroke={INK} strokeWidth={6} />
      <path d="M 320 260 Q 480 170 630 280" stroke="#C81E1E" strokeWidth={12} fill="none" strokeDasharray="30 18" />
      <path d="M 610 250 L 650 295 L 595 300 Z" fill="#C81E1E" />
      <Txt x={175} y={270} size={46}>大陸</Txt>
      <Txt x={760} y={510} size={46}>日本</Txt>
      <Txt x={480} y={600} size={60} color="#0F7B3F">最初の発見者は…？</Txt>
    </>
  ),
  // 最初に思いついた人
  thinker: () => (
    <>
      <Sky top="#efe7d8" bottom="#faf6ee" />
      <Person x={330} y={320} s={1.15} shirt="#6b8e4e" mood="think" />
      <Imo x={700} y={330} s={0.8} />
      <Txt x={700} y={520} size={46}>＋ 灰 ＝ ？</Txt>
      <Txt x={210} y={120} size={110} color="#C81E1E">?</Txt>
    </>
  ),
};

export const ILLUSTRATION_NAMES = Object.keys(Scenes);

export const Illustration: React.FC<{ name: string }> = ({ name }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scene = Scenes[name];
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      {scene ? (
        scene(frame / fps)
      ) : (
        // 素材欠損は黒画面にせず、見て分かる代替表示にする
        <>
          <rect width={W} height={H} fill="#ffdede" />
          <Txt x={W / 2} y={H / 2} size={56} color="#C81E1E">{`素材なし: ${name}`}</Txt>
        </>
      )}
    </svg>
  );
};
