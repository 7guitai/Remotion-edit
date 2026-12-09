import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import metrics from "../../data/metrics.json";

const FONT = "'Noto Sans JP', sans-serif";
const INK = "#1F1D1A";
const MUTED = "#766F63";
const BLUE = "#1E5B8E";
const COPPER = "#C66432";
const SLIP = "#D94326";
const DIAL_BG = "#FAF7F0";
const DIAL_RING = "#D6CFC1";

const pad = (n: number) => String(n).padStart(4, "0");

type Line = { id: string; text: string; start: number; end: number };
type MetricRow = [string, number, number, number, number, number];

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id] ?? 3.5;
  const next = edit.narration[i + 1]?.at ?? edit.duration;
  return {
    id: n.id,
    text: line.text,
    start: n.at - 0.05,
    end: Math.min(n.at + dur + 0.55, next - 0.08),
  };
});

function arcPath(cx: number, cy: number, r: number, startRad: number, endRad: number): string {
  const diff = Math.min(endRad - startRad, Math.PI * 1.999);
  if (diff <= 0.005) return "";
  // 0 rad = 真下（初期接点 -Z に対応）から時計回り
  const a0 = Math.PI / 2 + startRad;
  const a1 = Math.PI / 2 + startRad + diff;
  const x0 = cx + r * Math.cos(a0);
  const y0 = cy + r * Math.sin(a0);
  const x1 = cx + r * Math.cos(a1);
  const y1 = cy + r * Math.sin(a1);
  const large = diff > Math.PI ? 1 : 0;
  return `M ${cx} ${cy} L ${x0.toFixed(2)} ${y0.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${x1.toFixed(2)} ${y1.toFixed(2)} Z`;
}

const Dial: React.FC<{
  theta: number;
  color: string;
  secondaryColor?: string;
  splitRatio?: number;
  dimmed?: boolean;
  valueText: string;
  subText: string;
  legend: string;
  pulse?: number;
}> = ({ theta, color, secondaryColor, splitRatio, dimmed, valueText, subText, legend, pulse = 0 }) => {
  const cx = 105;
  const cy = 105;
  const r = 82;
  const clampedTheta = Math.max(0, Math.min(Math.PI * 2, theta));
  const needleAng = Math.PI / 2 + clampedTheta;
  const nx = cx + (r - 12) * Math.cos(needleAng);
  const ny = cy + (r - 12) * Math.sin(needleAng);

  const ticks = Array.from({ length: 12 }, (_, i) => {
    const a = (i * Math.PI * 2) / 12;
    const isMaj = i % 3 === 0;
    const r0 = isMaj ? r - 12 : r - 7;
    return {
      x1: cx + r0 * Math.cos(a),
      y1: cy + r0 * Math.sin(a),
      x2: cx + r * Math.cos(a),
      y2: cy + r * Math.sin(a),
      isMaj,
    };
  });

  return (
    <div style={{ width: 350, textAlign: "center", opacity: dimmed ? 0.35 : 1 }}>
      <svg width={210} height={210} viewBox="0 0 210 210" style={{ display: "block", margin: "0 auto" }}>
        <circle cx={cx} cy={cy} r={r} fill={DIAL_BG} stroke={DIAL_RING} strokeWidth={3} />
        {splitRatio !== undefined && secondaryColor ? (
          <>
            <path d={arcPath(cx, cy, r - 6, 0, clampedTheta * splitRatio)} fill={color} opacity={0.28} />
            <path
              d={arcPath(cx, cy, r - 6, clampedTheta * splitRatio, clampedTheta)}
              fill={secondaryColor}
              opacity={0.34}
            />
          </>
        ) : (
          <path d={arcPath(cx, cy, r - 6, 0, clampedTheta)} fill={color} opacity={0.22} />
        )}
        {ticks.map((tk, i) => (
          <line
            key={i}
            x1={tk.x1}
            y1={tk.y1}
            x2={tk.x2}
            y2={tk.y2}
            stroke={tk.isMaj ? "#8C8476" : "#BEB6A7"}
            strokeWidth={tk.isMaj ? 2.5 : 1.5}
          />
        ))}
        {/* 針 */}
        <line
          x1={cx}
          y1={cy}
          x2={nx}
          y2={ny}
          stroke={color}
          strokeWidth={5.5}
          strokeLinecap="round"
        />
        <circle cx={cx} cy={cy} r={7} fill={color} />
        {pulse > 0.05 && (
          <circle
            cx={cx}
            cy={cy}
            r={r + 4 + pulse * 10}
            fill="none"
            stroke={secondaryColor ?? color}
            strokeWidth={3}
            opacity={(1 - pulse) * 0.65}
          />
        )}
      </svg>
      <div
        style={{
          marginTop: 6,
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 34,
          color: color,
          fontVariantNumeric: "tabular-nums",
          letterSpacing: "0.01em",
        }}
      >
        {valueText}
      </div>
      <div
        style={{
          marginTop: 2,
          fontFamily: FONT,
          fontWeight: 500,
          fontSize: 22,
          color: MUTED,
          fontVariantNumeric: "tabular-nums",
        }}
      >
        {subText}
      </div>
      <div
        style={{
          marginTop: 8,
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 27,
          color: INK,
        }}
      >
        {legend}
      </div>
    </div>
  );
};

export const WheelShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const row = (metrics as MetricRow[])[Math.min(frame, metrics.length - 1)];
  const [shotId, blueTheta, copperTheta, blueRollCm, copperRollCm, copperSlipCm] = row;
  const shot = edit.shots.find((s) => s.id === shotId) ?? edit.shots[0];

  const line = LINES.find((l) => t >= l.start && t < l.end);
  const lineOpacity = line
    ? Math.min(
        interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" }),
        interpolate(line.end - t, [0, 0.14], [0, 1], { extrapolateRight: "clamp" }),
      )
    : 0;
  const lineRise = line
    ? interpolate(t - line.start, [0, 0.16], [8, 0], {
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      })
    : 0;

  // ゲージ表示フェード（C_closeup では非表示にして接点の拡大に集中させる）
  const showGauge = shot.gauge !== "none";
  const gaugeOpacity = showGauge
    ? Math.min(
        interpolate(t - shot.start, [0, 0.25], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        interpolate(shot.end - t, [0, 0.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
      )
    : 0;

  // E_sound でのリズムパルス
  const bluePulse = shot.gauge === "sound" && t >= 42.2 && t <= 48.2 ? ((t - 42.2) % 0.5) / 0.5 : 0;
  const copperPulse = shot.gauge === "sound" && t >= 42.2 && t <= 48.2 ? 0.5 + 0.4 * Math.sin(t * 28) : 0;

  let gaugeHeader = "各輪の回転と進んだ距離を比較";
  let leftProps = {
    theta: blueTheta,
    valueText: `${blueRollCm.toFixed(1)} cm`,
    subText: "1周 = 62.8 cm",
    legend: "青：大輪（R=10cm）",
    dimmed: false,
    secondaryColor: undefined as string | undefined,
    splitRatio: undefined as number | undefined,
    pulse: 0,
  };
  let rightProps = {
    theta: copperTheta,
    valueText: `${(copperRollCm + copperSlipCm).toFixed(1)} cm`,
    subText: "1周 = 31.4 cm",
    legend: "銅：小輪（r=5cm）",
    dimmed: false,
    secondaryColor: undefined as string | undefined,
    splitRatio: undefined as number | undefined,
    pulse: 0,
  };

  if (shot.gauge === "alone") {
    gaugeHeader = "小さい銅色の輪だけで1回転した場合";
    leftProps = {
      ...leftProps,
      valueText: "停止中",
      subText: "1周 = 62.8 cm",
      legend: "青：大輪",
      dimmed: true,
    };
    rightProps = {
      ...rightProps,
      valueText: `${copperRollCm.toFixed(1)} cm`,
      subText: "滑り 0.0 cm（本来の距離）",
      legend: "銅：半分しか進まない",
    };
  } else if (shot.gauge === "breakdown") {
    gaugeHeader = "進んだ距離の内訳を比較（転がり vs 滑り）";
    leftProps = {
      ...leftProps,
      valueText: `転がり ${blueRollCm.toFixed(1)} cm`,
      subText: "滑り 0.0 cm",
      legend: "青：転がるだけ",
    };
    rightProps = {
      ...rightProps,
      valueText: `滑り +${copperSlipCm.toFixed(1)} cm`,
      subText: `転がり ${copperRollCm.toFixed(1)} cm`,
      legend: "銅：半分は滑り",
      secondaryColor: SLIP,
      splitRatio: 0.5,
    };
  } else if (shot.gauge === "sound") {
    gaugeHeader = "接点の動きを音に変換して比較";
    leftProps = {
      ...leftProps,
      valueText: "一定のカチッ",
      subText: "30°ごとに等間隔",
      legend: "青：ズレなし",
      pulse: bluePulse,
    };
    rightProps = {
      ...rightProps,
      valueText: "刻み ＋ 滑り音",
      subText: "常に前へ擦れている",
      legend: "銅：回りながら滑る",
      secondaryColor: SLIP,
      splitRatio: 0.5,
      pulse: copperPulse,
    };
  }

  const endFade = interpolate(t, [edit.duration - 0.5, edit.duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#F2EEE5" }}>
      {/* 3DCG フレーム */}
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />

      {/* 上段：クリーンなメインテロップ（@nazenotane 風） */}
      {line && (
        <div
          style={{
            position: "absolute",
            top: 132,
            left: 36,
            right: 36,
            textAlign: "center",
            fontFamily: FONT,
            fontWeight: 700,
            fontSize: 40,
            lineHeight: 1.45,
            letterSpacing: "0.01em",
            color: INK,
            whiteSpace: "pre-line",
            opacity: lineOpacity,
            transform: `translateY(${lineRise}px)`,
          }}
        >
          {line.text}
        </div>
      )}

      {/* 上段：小さな補足ラベル */}
      <div
        style={{
          position: "absolute",
          top: 296,
          left: 60,
          right: 60,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 500,
          fontSize: 21,
          letterSpacing: "0.06em",
          color: MUTED,
        }}
      >
        {shot.sublabel}
      </div>

      {/* 下段：シミュレーション同期の2連比較ゲージ（YouTube Shorts UI より上に安全配置） */}
      {gaugeOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            bottom: 245,
            left: 60,
            right: 60,
            opacity: gaugeOpacity,
          }}
        >
          <div
            style={{
              textAlign: "center",
              fontFamily: FONT,
              fontWeight: 500,
              fontSize: 22,
              color: MUTED,
              marginBottom: 18,
              letterSpacing: "0.04em",
            }}
          >
            {gaugeHeader}
          </div>
          <div style={{ display: "flex", justifyContent: "space-around", alignItems: "flex-start" }}>
            <Dial color={BLUE} {...leftProps} />
            <Dial color={COPPER} {...rightProps} />
          </div>
        </div>
      )}

      {/* 終わりの静かなフェード */}
      <AbsoluteFill style={{ backgroundColor: "#F2EEE5", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
