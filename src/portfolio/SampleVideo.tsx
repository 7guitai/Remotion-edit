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
import { fontFamily } from "../theme";
import { SCENES, SCENE_LABELS } from "./scenes";
import { PALETTE } from "./parts";
import { Line, SampleProps, SCRIPT } from "./timing";

const BGM_VOLUME = 0.1;
// ナレーション中は BGM を少し下げる（ダッキング）
const BGM_DUCKED = 0.06;
const TRANSITION = 12;

export const SampleVideo: React.FC<SampleProps> = ({ lines, scenes }) => {
  const { durationInFrames } = useVideoConfig();

  const bgmVolume = (f: number) => {
    const fade = interpolate(
      f,
      [0, 20, durationInFrames - 50, durationInFrames],
      [0, 1, 1, 0],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
    );
    const speaking = lines.some((l) => f >= l.voiceFrom - 4 && f < l.to - 6);
    return fade * (speaking ? BGM_DUCKED : BGM_VOLUME);
  };

  return (
    <AbsoluteFill style={{ background: PALETTE.bg }}>
      <Background />

      {scenes.map((s, i) => {
        const Scene = SCENES[s.name];
        return (
          <Sequence
            key={s.name}
            from={s.from}
            durationInFrames={s.to - s.from + (i < scenes.length - 1 ? TRANSITION : 0)}
          >
            <SceneFrame
              length={s.to - s.from}
              last={i === scenes.length - 1}
              first={i === 0}
            >
              <Scene beats={s.beats} length={s.to - s.from} />
            </SceneFrame>
            <ChapterLabel label={SCENE_LABELS[s.name]} />
            {i > 0 ? <Audio src={staticFile("se/whoosh.wav")} volume={0.35} /> : null}
          </Sequence>
        );
      })}

      {lines.map((l, i) => (
        <Sequence key={i} from={l.from} durationInFrames={l.to - l.from}>
          <Subtitle line={l} />
          {l.voice ? (
            <Sequence from={l.voiceFrom - l.from}>
              <Audio src={staticFile(l.voice)} />
            </Sequence>
          ) : null}
        </Sequence>
      ))}

      <Audio
        src={staticFile(`bgm/${SCRIPT.bgm.file}`)}
        volume={bgmVolume}
        loop
        loopVolumeCurveBehavior="extend"
      />
    </AbsoluteFill>
  );
};

// シーンの切り替え：右から入って左へ抜ける
const SceneFrame: React.FC<{
  length: number;
  first: boolean;
  last: boolean;
  children: React.ReactNode;
}> = ({ length, first, last, children }) => {
  const frame = useCurrentFrame();
  const enter = first
    ? 1
    : interpolate(frame, [0, TRANSITION], [0, 1], {
        extrapolateRight: "clamp",
      });
  const exit = last
    ? 0
    : interpolate(frame, [length, length + TRANSITION], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
  const ease = (t: number) => 1 - Math.pow(1 - t, 3);
  const x = (1 - ease(enter)) * 160 - ease(exit) * 160;
  const opacity = Math.min(enter, 1 - exit);
  // ゆっくりズーム（静止画を動かすケン・バーンズ風）
  const zoom = interpolate(frame, [0, length], [1, 1.04]);
  return (
    <AbsoluteFill
      style={{
        opacity,
        transform: `translateX(${x}px) scale(${zoom})`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const dots = Array.from({ length: 18 }, (_, i) => i);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 30% 20%, #ffffff 0%, ${PALETTE.bg} 55%, #f6ead6 100%)`,
      }}
    >
      {dots.map((i) => {
        const x = (i * 263) % 1920;
        const y = ((i * 157 + frame * (0.4 + (i % 3) * 0.2)) % 1240) - 80;
        const r = 10 + (i % 4) * 8;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: 1080 - y,
              width: r * 2,
              height: r * 2,
              borderRadius: "50%",
              background: i % 2 ? PALETTE.gold : PALETTE.navy,
              opacity: 0.06,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const ChapterLabel: React.FC<{ label: string }> = ({ label }) => {
  const frame = useCurrentFrame();
  const x = interpolate(frame, [4, 16], [-420, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        top: 44,
        left: 0,
        transform: `translateX(${x}px)`,
        background: PALETTE.navy,
        color: "white",
        fontFamily,
        fontWeight: 800,
        fontSize: 34,
        padding: "12px 40px 12px 56px",
        borderRadius: "0 40px 40px 0",
        boxShadow: "0 6px 16px rgba(0,0,0,0.15)",
      }}
    >
      {label}
    </div>
  );
};

// 字幕：「|」で区切ったかたまりを、ナレーションの長さに合わせて順に出す
const Subtitle: React.FC<{ line: Line }> = ({ line }) => {
  const frame = useCurrentFrame();
  const chunks = line.text.split("|");
  const total = chunks.reduce((s, c) => s + c.length, 0);
  const start = line.voiceFrom - line.from;
  const span = line.to - line.from - start;
  let acc = 0;
  let current = chunks[0];
  for (const c of chunks) {
    const at = start + (acc / total) * span;
    if (frame >= at - 3) {
      current = c;
    }
    acc += c.length;
  }
  const appear = interpolate(frame, [0, 5], [0, 1], {
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 56,
        display: "flex",
        justifyContent: "center",
        opacity: appear,
      }}
    >
      <div
        style={{
          fontFamily,
          fontWeight: 800,
          fontSize: 60,
          letterSpacing: "0.04em",
          color: "white",
          WebkitTextStroke: `12px ${PALETTE.navy}`,
          paintOrder: "stroke fill",
          textShadow: "0 6px 12px rgba(0,0,0,0.25)",
          whiteSpace: "nowrap",
        }}
      >
        <Highlight text={current} />
      </div>
    </div>
  );
};

// 数字と「72の法則」を黄色で強調
const Highlight: React.FC<{ text: string }> = ({ text }) => {
  const parts = text.split(/(72の法則|[0-9０-９.]+(?:％|年|倍)?)/);
  return (
    <>
      {parts.map((p, i) =>
        i % 2 === 1 ? (
          <span key={i} style={{ color: PALETTE.yellow }}>
            {p}
          </span>
        ) : (
          <span key={i}>{p}</span>
        ),
      )}
    </>
  );
};
