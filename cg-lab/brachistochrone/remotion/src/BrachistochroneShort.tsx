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
const GOLD = "#C9921A";
const CARD_BG = "rgba(250, 247, 240, 0.88)";
const CARD_BORDER = "#D8D1C4";

const pad = (n: number) => String(n).padStart(4, "0");

type Line = { id: string; text: string; start: number; end: number };
type MetricRow = [string, number, number, number, number, number, number, number, number];

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id] ?? 5.5;
  const next = edit.narration[i + 1]?.at ?? edit.duration;
  return {
    id: n.id,
    text: line.text,
    start: n.at - 0.05,
    end: Math.min(n.at + dur + 0.5, next - 0.08),
  };
});

const MeterCard: React.FC<{
  title: string;
  color: string;
  value: string;
  sub: string;
  ratio: number;
  badge?: string;
}> = ({ title, color, value, sub, ratio, badge }) => (
  <div
    style={{
      width: 430,
      background: CARD_BG,
      border: `2px solid ${CARD_BORDER}`,
      borderRadius: 20,
      padding: "18px 24px",
      boxShadow: "0 6px 20px rgba(31, 29, 26, 0.07)",
    }}
  >
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
      <span style={{ fontFamily: FONT, fontWeight: 700, fontSize: 25, color }}>{title}</span>
      {badge && (
        <span
          style={{
            fontFamily: FONT,
            fontWeight: 700,
            fontSize: 20,
            color: "#fff",
            background: color,
            borderRadius: 999,
            padding: "3px 14px",
          }}
        >
          {badge}
        </span>
      )}
    </div>
    <div
      style={{
        marginTop: 6,
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: 44,
        color: INK,
        fontVariantNumeric: "tabular-nums",
      }}
    >
      {value}
    </div>
    <div
      style={{
        marginTop: 10,
        height: 12,
        borderRadius: 6,
        background: "#E6E0D4",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          width: `${Math.max(0, Math.min(100, ratio * 100))}%`,
          height: "100%",
          borderRadius: 6,
          background: color,
        }}
      />
    </div>
    <div
      style={{
        marginTop: 8,
        fontFamily: FONT,
        fontWeight: 500,
        fontSize: 20,
        color: MUTED,
        fontVariantNumeric: "tabular-nums",
      }}
    >
      {sub}
    </div>
  </div>
);

export const BrachistochroneShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const row = (metrics as MetricRow[])[Math.min(frame, metrics.length - 1)];
  const [shotId, tau, blueV, copperV, blueDist, copperDist, goldV, blueFin, copperFin] = row;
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

  const showHud = shot.hud !== "none";
  const hudOpacity = showHud
    ? Math.min(
        interpolate(t - shot.start, [0, 0.25], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        interpolate(shot.end - t, [0, 0.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
      )
    : 0;

  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const tCopper = Math.min(tau, 0.628);
  const tBlue = Math.min(tau, 0.744);

  return (
    <AbsoluteFill style={{ backgroundColor: "#F2EEE5" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />

      {/* 上段：クリーンな2行テロップ */}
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

      {/* 上段：補足ラベル */}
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

      {/* 下段：シミュレーション同期の2連比較HUD（YouTube Shorts UI より上に安全配置） */}
      {hudOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            bottom: 245,
            left: 60,
            right: 60,
            opacity: hudOpacity,
          }}
        >
          {shot.hud === "speed" && (
            <div style={{ display: "flex", justifyContent: "space-between", gap: 24 }}>
              <MeterCard
                title="青：直線（104cm）"
                color={BLUE}
                value={`${blueV.toFixed(2)} m/s`}
                sub={`進んだ距離 ${(blueDist * 100).toFixed(0)} cm`}
                ratio={blueV / 2.85}
              />
              <MeterCard
                title="銅：カーブ（112cm）"
                color={COPPER}
                value={`${copperV.toFixed(2)} m/s`}
                sub={`進んだ距離 ${(copperDist * 100).toFixed(0)} cm`}
                ratio={copperV / 2.85}
                badge={copperV > blueV + 0.15 ? "急加速" : undefined}
              />
            </div>
          )}

          {shot.hud === "finish" && (
            <div style={{ display: "flex", justifyContent: "space-between", gap: 24 }}>
              <MeterCard
                title="青：直線"
                color={BLUE}
                value={`${tBlue.toFixed(2)} 秒`}
                sub={blueFin ? "ゴール到着（+0.12秒 遅れ）" : "走行中…"}
                ratio={blueDist / 1.043}
              />
              <MeterCard
                title="銅：サイクロイド"
                color={COPPER}
                value={`${tCopper.toFixed(2)} 秒`}
                sub={copperFin ? "ゴール到着！（最短タイム）" : "走行中…"}
                ratio={copperDist / 1.12}
                badge={copperFin ? "先着！" : undefined}
              />
            </div>
          )}

          {shot.hud === "compare" && (
            <div style={{ display: "flex", justifyContent: "space-between", gap: 24 }}>
              <MeterCard
                title="青：直線（104cm）"
                color={BLUE}
                value={blueFin ? "0.74 秒" : `${blueV.toFixed(2)} m/s`}
                sub={`平均 1.40 m/s ｜ 距離 最短`}
                ratio={blueDist / 1.043}
              />
              <MeterCard
                title="銅：カーブ（112cm）"
                color={COPPER}
                value={copperFin ? "0.63 秒" : `${copperV.toFixed(2)} m/s`}
                sub={`平均 1.78 m/s ｜ 距離 +7%`}
                ratio={copperDist / 1.12}
                badge={copperFin ? "圧勝" : undefined}
              />
            </div>
          )}

          {shot.hud === "tautochrone" && (
            <div style={{ display: "flex", justifyContent: "space-between", gap: 24 }}>
              <MeterCard
                title="銅：頂上から"
                color={COPPER}
                value={`${tCopper.toFixed(2)} 秒`}
                sub={copperFin ? "同時ゴール！（距離 112cm）" : `速度 ${copperV.toFixed(2)} m/s`}
                ratio={tCopper / 0.628}
                badge={copperFin ? "同時着" : undefined}
              />
              <MeterCard
                title="金：途中から"
                color={GOLD}
                value={`${tCopper.toFixed(2)} 秒`}
                sub={copperFin ? "同時ゴール！（距離 82cm）" : `速度 ${goldV.toFixed(2)} m/s`}
                ratio={tCopper / 0.628}
                badge={copperFin ? "同時着" : undefined}
              />
            </div>
          )}
        </div>
      )}

      <AbsoluteFill style={{ backgroundColor: "#F2EEE5", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
