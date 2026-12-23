import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { C, clamp01, H, lerp, ramp, sceneOpacity, serif, W } from "./kit";
import { MathShortProps } from "./timeline";

// v2 型（掛け合い・答えを伏せた問い・最後に問題を残す）の1本目
// 「表表」と「表裏」、平均で先に出るのはどっち？ → 表裏 4回 / 表表 6回
// ゴールド = 表表を待つ人、シアン = 表裏を待つ人

const BGM_VOLUME = 0.06;
const ZUNDA = "#8BD35A";
const RED = "#FF6B6B";

const beat = (t: number, start: number, dur = 0.5) => {
  const x = (t - start) / dur;
  return x <= 0 || x >= 1 ? 1 : 1 + 0.15 * Math.sin(Math.PI * x);
};

const Txt: React.FC<{
  x: number;
  y: number;
  size?: number;
  color?: string;
  opacity?: number;
  scale?: number;
  weight?: number;
  children: React.ReactNode;
}> = ({ x, y, size = 56, color = C.white, opacity = 1, scale = 1, weight = 700, children }) =>
  opacity <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: x - 500,
        width: 1000,
        top: y - size * 0.75,
        textAlign: "center",
        fontFamily: serif,
        fontWeight: weight,
        fontSize: size,
        lineHeight: 1.5,
        color,
        opacity,
        whiteSpace: "nowrap",
        transform: `scale(${scale})`,
      }}
    >
      {children}
    </div>
  );

// コイン（表=金、裏=銀）。flip は 0→1 で裏返りながら現れる
const Coin: React.FC<{ x: number; y: number; r: number; heads: boolean; flip?: number; ring?: string; opacity?: number }> = ({
  x,
  y,
  r,
  heads,
  flip = 1,
  ring,
  opacity = 1,
}) => {
  if (flip <= 0 || opacity <= 0) return null;
  const sy = Math.abs(Math.cos((1 - flip) * Math.PI * 2)) * 0.85 + 0.15 * flip;
  const lift = Math.sin(flip * Math.PI) * r * 0.8;
  return (
    <g opacity={opacity} transform={`translate(${x} ${y - lift}) scale(1 ${flip >= 1 ? 1 : sy})`}>
      {ring ? <circle r={r + 12} fill="none" stroke={ring} strokeWidth={8} /> : null}
      <circle r={r} fill={heads ? "#D9B45A" : "#9AA3AD"} stroke={heads ? "#F6E2B8" : "#D8DEE4"} strokeWidth={5} />
      <circle r={r * 0.8} fill="none" stroke={heads ? "#9C7A3C" : "#5F6770"} strokeWidth={3} />
      <text
        y={r * 0.33}
        textAnchor="middle"
        fontFamily={serif}
        fontWeight={700}
        fontSize={r * 0.95}
        fill={heads ? "#4A3510" : "#2A2F35"}
      >
        {heads ? "表" : "裏"}
      </text>
    </g>
  );
};

const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; color: string; k: number; curve?: number }> = ({
  x1,
  y1,
  x2,
  y2,
  color,
  k,
  curve = 0,
}) => {
  if (k <= 0) return null;
  const mx = (x1 + x2) / 2 + curve;
  const my = (y1 + y2) / 2;
  const d = `M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`;
  const ang = Math.atan2(y2 - my, x2 - mx);
  const hx = x2 - Math.cos(ang) * 6;
  const hy = y2 - Math.sin(ang) * 6;
  return (
    <g opacity={k}>
      <path d={d} fill="none" stroke={color} strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
      {k > 0.95 ? (
        <polygon
          points={`${x2},${y2} ${hx - Math.cos(ang - 0.5) * 34},${hy - Math.sin(ang - 0.5) * 34} ${hx - Math.cos(ang + 0.5) * 34},${hy - Math.sin(ang + 0.5) * 34}`}
          fill={color}
        />
      ) : null}
    </g>
  );
};

// シーン1: 実際に投げてみる（表表: 7回、表裏: 4回）
const SEQ_A = [true, false, true, false, false, true, true];
const SEQ_B = [true, true, true, false];

export const CoinRace: React.FC<MathShortProps> = ({ narration, starts, durs, voices, bgm }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const at = (i: number, k = 0) => (starts[i] ?? 0) + (durs[i] ?? 0) * k;
  const end = durationInFrames / fps;

  // ---- 上部：ずっと出しておく問い ----
  const titleScale = 1 + 0.04 * Math.sin(t * 3) * (1 - ramp(t, 3, 1));

  // ---- シーン1：コイン投げ（0 〜 at(2)）----
  const s1 = sceneOpacity(t, 0, at(2));
  const STEP = 0.62;
  const laneY = [720, 1080];
  const coinX = (i: number) => 150 + i * 130;
  const lane = (seq: boolean[], y: number, color: string, label: string) => {
    const shown = seq.filter((_, i) => t > 0.15 + i * STEP).length;
    const done = shown === seq.length && t > 0.15 + (seq.length - 1) * STEP + 0.4;
    return (
      <g>
        {seq.map((h, i) => (
          <Coin
            key={i}
            x={coinX(i)}
            y={y}
            r={54}
            heads={h}
            flip={clamp01((t - 0.15 - i * STEP) / 0.4)}
            ring={done && i >= seq.length - 2 ? color : undefined}
          />
        ))}
        <text x={60} y={y - 105} fontFamily={serif} fontWeight={700} fontSize={50} fill={color}>
          {label}
        </text>
        <text x={1020} y={y - 105} textAnchor="end" fontFamily={serif} fontWeight={700} fontSize={50} fill={done ? color : C.white}>
          {shown}回{done ? " 出た！" : ""}
        </text>
      </g>
    );
  };

  // ---- シーン2：10万回の平均（at(2) 〜 at(6)）----
  const s2 = sceneOpacity(t, at(2), at(6));
  const sim = clamp01((t - at(2)) / Math.max(durs[2] ?? 1, 0.5));
  const trials = Math.round(100000 * Math.pow(sim, 2.2));
  const noise = (seed: number) => Math.sin(t * 13 + seed) * 1.6 * (1 - sim);
  const avgB = 4 + noise(1);
  const avgA = 6 + noise(2.3);
  const BAR_X = 300;
  const UNIT = 100; // 1回 = 100px
  const showB = ramp(t, at(3), 0.3);
  const showA = ramp(t, at(4), 0.3);

  // ---- シーン3：次の1回で差がつく（at(6) 〜 at(10)）----
  const s3 = sceneOpacity(t, at(6), at(10));
  const colX = [290, 790];
  const left = ramp(t, at(7, 0.1), 0.6);
  const right = ramp(t, at(8, 0.1), 0.6);
  const muda = ramp(t, at(9), 0.4);

  // ---- シーン4：4回以内に出ている確率（at(10) 〜 at(11)）----
  const s4 = sceneOpacity(t, at(10), at(11));
  const g4 = ramp(t, at(10, 0.25), 1.2);

  // ---- シーン5：問題（at(11) 〜 最後）----
  const s5 = sceneOpacity(t, at(11), end + 1);
  const qPulse = 1 + 0.06 * Math.sin(t * 6);

  // ---- 下部：掛け合いのセリフ ----
  const cur = narration.findIndex((_, i) => t >= at(i) - 0.1 && t < (narration[i + 1] ? at(i + 1) - 0.1 : end + 1));

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {/* 上部の問い（最初のフレームから） */}
      <div
        style={{
          position: "absolute",
          top: 150,
          width: W,
          textAlign: "center",
          fontFamily: serif,
          fontWeight: 700,
          lineHeight: 1.35,
          transform: `scale(${titleScale})`,
        }}
      >
        <div style={{ fontSize: 92 }}>
          <span style={{ color: C.a }}>「表表」</span>
          <span style={{ color: C.white, fontSize: 70 }}>と</span>
          <span style={{ color: C.b }}>「表裏」</span>
        </div>
        <div style={{ fontSize: 80, color: C.white }}>先に出るのはどっち？</div>
      </div>

      <svg width={W} height={H} style={{ position: "absolute" }}>
        {/* シーン1 */}
        <g opacity={s1}>
          {lane(SEQ_A, laneY[0], C.a, "「表表」を待つ")}
          {lane(SEQ_B, laneY[1], C.b, "「表裏」を待つ")}
        </g>

        {/* シーン2 */}
        <g opacity={s2}>
          <text x={W / 2} y={620} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={54} fill={C.white}>
            試した回数 {trials.toLocaleString("ja-JP")}回
          </text>
          <text x={BAR_X - 30} y={835} textAnchor="end" fontFamily={serif} fontWeight={700} fontSize={64} fill={C.b}>
            表裏
          </text>
          <rect x={BAR_X} y={770} width={avgB * UNIT * ramp(t, at(2), 0.6)} height={90} rx={12} fill={C.b} />
          <text x={BAR_X} y={940} fontFamily={serif} fontWeight={700} fontSize={56} fill={C.b} opacity={showB}>
            平均 {(t >= at(3) ? 4 : avgB).toFixed(1)}回
          </text>
          <text x={BAR_X - 30} y={1105} textAnchor="end" fontFamily={serif} fontWeight={700} fontSize={64} fill={C.a}>
            表表
          </text>
          <rect x={BAR_X} y={1040} width={avgA * UNIT * ramp(t, at(2), 0.6)} height={90} rx={12} fill={C.a} />
          <text x={BAR_X} y={1210} fontFamily={serif} fontWeight={700} fontSize={56} fill={C.a} opacity={showA}>
            平均 {(t >= at(4) ? 6 : avgA).toFixed(1)}回
          </text>
        </g>

        {/* シーン3 */}
        <g opacity={s3}>
          {[0, 1].map((c) => (
            <g key={c}>
              <text x={colX[c]} y={600} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={54} fill={c === 0 ? C.a : C.b}>
                {c === 0 ? "「表表」を待つ" : "「表裏」を待つ"}
              </text>
              <Coin x={colX[c]} y={720} r={62} heads flip={ramp(t, at(6), 0.4)} />
              <text x={colX[c]} y={850} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={44} fill={C.white} opacity={ramp(t, at(6, 0.4), 0.3) * (1 - ramp(t, at(7) - 0.2, 0.2))}>
                次の1回は？
              </text>
            </g>
          ))}
          {/* 左：裏が出たらふりだし */}
          <Arrow x1={colX[0]} y1={800} x2={colX[0]} y2={900} color={RED} k={left} />
          <Coin x={colX[0]} y={980} r={62} heads={false} flip={left} ring={RED} />
          <g opacity={ramp(t, at(7, 0.5), 0.4)}>
            <rect x={colX[0] - 170} y={1100} width={340} height={110} rx={20} fill="none" stroke={RED} strokeWidth={6} />
            <text x={colX[0]} y={1175} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={60} fill={RED}>
              ふりだし
            </text>
            <text x={colX[0]} y={1290} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={42} fill={C.white}>
              表が0個に戻る
            </text>
          </g>
          {/* 右：表が出ても表1つのまま */}
          <Arrow x1={colX[1]} y1={800} x2={colX[1]} y2={900} color={C.b} k={right} />
          <Coin x={colX[1]} y={980} r={62} heads flip={right} ring={C.b} />
          <g opacity={ramp(t, at(8, 0.5), 0.4)} transform={`translate(${colX[1]} 1155) scale(${beat(t, at(9))}) translate(${-colX[1]} -1155)`}>
            <rect x={colX[1] - 200} y={1100} width={400} height={110} rx={20} fill="none" stroke={C.b} strokeWidth={6} />
            <text x={colX[1]} y={1175} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={56} fill={C.b}>
              表が1つのまま
            </text>
            <text x={colX[1]} y={1290} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={42} fill={C.white} opacity={muda}>
              失敗がムダにならない
            </text>
          </g>
        </g>

        {/* シーン4 */}
        <g opacity={s4}>
          <text x={W / 2} y={620} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={56} fill={C.white}>
            4回投げるまでに出る確率
          </text>
          {[
            { x: 330, p: 0.6875, c: C.b, name: "表裏" },
            { x: 750, p: 0.5, c: C.a, name: "表表" },
          ].map((b) => {
            const hh = 520 * b.p * g4;
            return (
              <g key={b.name}>
                <rect x={b.x - 110} y={1220 - hh} width={220} height={hh} rx={14} fill={b.c} />
                <text x={b.x} y={1200 - hh} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={80} fill={b.c}>
                  {Math.round(b.p * 100 * g4)}%
                </text>
                <text x={b.x} y={1300} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={64} fill={b.c}>
                  {b.name}
                </text>
              </g>
            );
          })}
        </g>

        {/* シーン5 */}
        <g opacity={s5}>
          <text x={W / 2} y={610} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={60} fill={C.white}>
            同じコインで競争
          </text>
          {[true, true, true].map((h, i) => (
            <Coin key={`a${i}`} x={330 + i * 210} y={760} r={78} heads={h} flip={ramp(t, at(11, 0.15) + i * 0.15, 0.4)} />
          ))}
          <text x={W / 2} y={935} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={72} fill={C.white} opacity={ramp(t, at(11, 0.35), 0.3)}>
            VS
          </text>
          {[false, true, true].map((h, i) => (
            <Coin key={`b${i}`} x={330 + i * 210} y={1080} r={78} heads={h} flip={ramp(t, at(11, 0.45) + i * 0.15, 0.4)} />
          ))}
          <g opacity={ramp(t, at(11, 0.75), 0.3)} transform={`translate(${W / 2} 1250) scale(${qPulse}) translate(${-W / 2} -1250)`}>
            <text x={W / 2} y={1275} textAnchor="middle" fontFamily={serif} fontWeight={700} fontSize={66} fill={C.a}>
              8割以上勝つのは？
            </text>
          </g>
        </g>
      </svg>

      {/* 下部：セリフ */}
      {cur >= 0 ? (
        <Bubble
          who={(narration[cur] as { who?: string }).who ?? "t"}
          text={narration[cur].text}
          k={ramp(t, at(cur) - 0.1, 0.2)}
        />
      ) : null}

      {voices.map((v, i) =>
        v ? (
          <Sequence key={i} from={Math.round(starts[i] * fps)}>
            <Audio src={staticFile(v)} />
          </Sequence>
        ) : null,
      )}
      {bgm ? (
        <Audio
          src={staticFile(`bgm/${bgm}`)}
          volume={(f) =>
            interpolate(f, [0, 20, durationInFrames - 45, durationInFrames], [0, BGM_VOLUME, BGM_VOLUME, 0], {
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

// 先生（白）とずんだもん（緑）の吹き出し
const Bubble: React.FC<{ who: string; text: string; k: number }> = ({ who, text, k }) => {
  const zunda = who === "s";
  const color = zunda ? ZUNDA : C.white;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        width: W - 120,
        top: 1390,
        minHeight: 300,
        opacity: k,
        transform: `translateY(${lerp(14, 0, k)}px)`,
        display: "flex",
        flexDirection: "column",
        alignItems: zunda ? "flex-end" : "flex-start",
        gap: 14,
      }}
    >
      <div
        style={{
          fontFamily: serif,
          fontWeight: 700,
          fontSize: 40,
          color: C.bg,
          background: color,
          borderRadius: 40,
          padding: "4px 28px",
        }}
      >
        {zunda ? "ずんだもん" : "先生"}
      </div>
      <div
        style={{
          fontFamily: serif,
          fontWeight: 700,
          fontSize: 54,
          lineHeight: 1.45,
          color,
          border: `4px solid ${color}`,
          borderRadius: 28,
          padding: "22px 34px",
          background: "rgba(255,255,255,0.06)",
          textAlign: "left",
        }}
      >
        {text}
      </div>
    </div>
  );
};
