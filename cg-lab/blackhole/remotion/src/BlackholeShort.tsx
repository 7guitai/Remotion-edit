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
const SHADOW = "0 2px 10px rgba(0,0,0,0.88), 0 0 24px rgba(0,0,0,0.7)";
const AMBER = "#FFC448";
const YELLOW = "#FFD21F";
const CYAN = "#78C8FF";
const RED = "#FF4D4D";

const pad = (n: number) => String(n).padStart(4, "0");

type Line = { id: string; text: string; start: number; end: number };
type MetricRow = [number, string, string, string];

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id] ?? 5.0;
  const next = edit.narration[i + 1]?.at ?? edit.duration;
  return {
    id: n.id,
    text: line.text,
    start: n.at - 0.05,
    end: Math.min(n.at + dur + 0.55, next - 0.08),
  };
});

export const BlackholeShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const row = (metrics as MetricRow[])[Math.min(frame, metrics.length - 1)];
  const [logW, targetName, targetDim, lightTime] = row;
  const scaleProgress = interpolate(logW, [1.85, 12.18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // 冒頭フック用の黄色い「？」バッジ（0.4s〜4.4s）
  const qOpacity =
    t >= 0.3 && t <= 4.4
      ? Math.min(
          interpolate(t, [0.3, 0.55], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
          interpolate(t, [4.0, 4.4], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        )
      : 0;
  const qScale = interpolate(t, [0.3, 0.65], [0.6, 1.0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.back(1.6)),
  });

  // 終盤の「太陽系 vs TON 618」比較ガイド線＆赤い点（39.5s〜47.5s）
  const proofOpacity =
    t >= 39.2 && t <= 47.6
      ? Math.min(
          interpolate(t, [39.2, 39.8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
          interpolate(t, [47.0, 47.6], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        )
      : 0;
  const guideWidth = interpolate(t, [39.6, 40.8], [0, 320], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  const line = LINES.find((l) => t >= l.start && t < l.end);
  const lineOpacity = line
    ? Math.min(
        interpolate(t - line.start, [0, 0.16], [0, 1], { extrapolateRight: "clamp" }),
        interpolate(line.end - t, [0, 0.14], [0, 1], { extrapolateRight: "clamp" }),
      )
    : 0;
  const lineRise = line
    ? interpolate(t - line.start, [0, 0.18], [10, 0], {
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      })
    : 0;

  const endFade = interpolate(t, [edit.duration - 0.7, edit.duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />

      <AbsoluteFill
        style={{
          background:
            "linear-gradient(rgba(0,0,0,0.48) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 64%, rgba(0,0,0,0.58) 100%)",
        }}
      />

      {/* 上段：リアルタイム・スケールインジケーター */}
      <div style={{ position: "absolute", top: 120, left: 56, right: 56, textAlign: "center", fontFamily: FONT }}>
        <div
          style={{
            display: "inline-block",
            background: "rgba(8, 12, 22, 0.72)",
            border: "1px solid rgba(255, 255, 255, 0.18)",
            borderRadius: 18,
            padding: "14px 28px",
            backdropFilter: "blur(8px)",
          }}
        >
          <div style={{ fontWeight: 700, fontSize: 34, color: "#fff", letterSpacing: "0.03em", textShadow: SHADOW }}>
            {targetName}
          </div>
          <div style={{ marginTop: 4, fontWeight: 700, fontSize: 30, color: AMBER, fontVariantNumeric: "tabular-nums" }}>
            {targetDim}
          </div>
          <div
            style={{
              marginTop: 10,
              width: 520,
              height: 6,
              borderRadius: 3,
              background: "rgba(255, 255, 255, 0.18)",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${scaleProgress * 100}%`,
                height: "100%",
                background: `linear-gradient(90deg, ${CYAN}, ${AMBER})`,
              }}
            />
          </div>
          <div style={{ marginTop: 8, fontWeight: 500, fontSize: 21, color: CYAN, fontVariantNumeric: "tabular-nums" }}>
            画面横幅：{lightTime}
          </div>
        </div>
      </div>

      {/* 冒頭フック：黄色い「？」バッジ */}
      {qOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            top: 660,
            left: 0,
            right: 0,
            textAlign: "center",
            opacity: qOpacity,
            transform: `scale(${qScale})`,
            fontFamily: FONT,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              width: 96,
              height: 96,
              borderRadius: 48,
              background: "rgba(255, 210, 31, 0.18)",
              border: `4px solid ${YELLOW}`,
              color: YELLOW,
              fontWeight: 700,
              fontSize: 60,
              textShadow: SHADOW,
            }}
          >
            ？
          </div>
        </div>
      )}

      {/* 終盤：TON 618 の影の中の「太陽系（赤い点）」とガイド線比較 */}
      {proofOpacity > 0.01 && (
        <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: proofOpacity }}>
          {/* 中心の赤い点（太陽系全体のサイズ） */}
          <div
            style={{
              position: "absolute",
              left: 540 - 6,
              top: 960 - 6,
              width: 12,
              height: 12,
              borderRadius: 6,
              background: RED,
              boxShadow: `0 0 14px ${RED}`,
            }}
          />
          {/* ガイド線とラベル */}
          <svg
            width={1080}
            height={1920}
            style={{ position: "absolute", inset: 0 }}
          >
            <line
              x1={540}
              y1={960}
              x2={540 + guideWidth * 0.55}
              y2={960 - guideWidth * 0.45}
              stroke={RED}
              strokeWidth={3}
              strokeDasharray="8 6"
            />
            <line
              x1={540 + guideWidth * 0.55}
              y1={960 - guideWidth * 0.45}
              x2={540 + guideWidth * 0.55 + 160}
              y2={960 - guideWidth * 0.45}
              stroke={RED}
              strokeWidth={3}
            />
          </svg>
          <div
            style={{
              position: "absolute",
              left: 540 + guideWidth * 0.55 + 12,
              top: 960 - guideWidth * 0.45 - 58,
              fontFamily: FONT,
              fontWeight: 700,
              fontSize: 24,
              color: "#fff",
              background: "rgba(255, 77, 77, 0.88)",
              padding: "6px 14px",
              borderRadius: 10,
              boxShadow: SHADOW,
            }}
          >
            太陽系（90億km）
          </div>
        </div>
      )}

      {/* 下段：シネマティック字幕 */}
      {line && (
        <div
          style={{
            position: "absolute",
            bottom: 300,
            left: 44,
            right: 44,
            textAlign: "center",
            fontFamily: FONT,
            fontWeight: 700,
            fontSize: 48,
            lineHeight: 1.42,
            letterSpacing: "0.02em",
            color: "#fff",
            whiteSpace: "pre-line",
            opacity: lineOpacity,
            transform: `translateY(${lineRise}px)`,
            textShadow: SHADOW,
          }}
        >
          {line.text}
        </div>
      )}

      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
