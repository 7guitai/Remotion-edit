import React from "react";
import {
  AbsoluteFill, Audio, CalculateMetadataFunction, Img, interpolate, Sequence, Series, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { SunburstRotatingBg } from "../shorts2ch/SunburstRotatingBg";
import { toFrameTimeline } from "../timeline";
import { Card } from "./Card";
import { BOX, fitCard, fitStack } from "./layout";
import type { TrendCard, TrendCut, TrendStoryboard } from "./types";

export type TrendShortProps = { storyboard: TrendStoryboard; fps?: number };

const withTimes = (sb: TrendStoryboard) => {
  let cum = 0;
  return sb.cuts.map((c) => {
    const start_ms = cum;
    cum += c.duration_ms;
    return { ...c, start_ms, end_ms: cum };
  });
};

export const calculateTrendShortMetadata: CalculateMetadataFunction<TrendShortProps> = ({ props }) => {
  const fps = props.fps ?? props.storyboard.fps;
  return { durationInFrames: toFrameTimeline(withTimes(props.storyboard), fps).totalFrames, fps,
    width: props.storyboard.width, height: props.storyboard.height };
};

// 中央の写真（カット中にゆっくり寄る）
const Photo: React.FC<{ cut: TrendCut; dir: string; durationInFrames: number }> = ({ cut, dir, durationInFrames }) => {
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, durationInFrames], [1.0, 1.07]);
  const b = BOX.photo;
  return (
    <div style={{ position: "absolute", left: b.x, top: b.y, width: b.w, height: b.h, overflow: "hidden", background: "#222" }}>
      <Img src={staticFile(`${dir}/${cut.photo.src}`)}
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: cut.photo.position ?? "50% 50%",
          transform: `scale(${zoom})` }} />
    </div>
  );
};

const TopCard: React.FC<{ card: TrendCard }> = ({ card }) => {
  const b = BOX.top;
  const { fontSize, height } = fitCard(card.text, b.w, b.maxH, b.maxSize * (card.fontScale ?? 1), b.minSize);
  return (
    <div style={{ position: "absolute", left: b.x, top: Math.max(b.minY, b.bottomY - height), width: b.w }}>
      <Card text={card.text} role={card.role} fontSize={fontSize} delayMs={card.delay_ms} enter={card.enter ?? "left"} />
    </div>
  );
};

const BottomStack: React.FC<{ cards: TrendCard[] }> = ({ cards }) => {
  const b = BOX.bottom;
  const { fontSize } = fitStack(cards.map((c) => c.text), cards.length === 1 ? (cards[0].fontScale ?? 1) : 1);
  return (
    <div style={{ position: "absolute", left: b.x, top: b.y, width: b.w, display: "flex", flexDirection: "column", gap: 14 }}>
      {cards.map((c, i) => (
        <Card key={i} text={c.text} role={c.role} delayMs={c.delay_ms} enter={c.enter ?? "pop"}
          fontSize={fontSize} />
      ))}
    </div>
  );
};

const CardAudio: React.FC<{ card: TrendCard; sb: TrendStoryboard; isTop: boolean }> = ({ card, sb, isTop }) => {
  const { fps } = useVideoConfig();
  const from = Math.round(((card.delay_ms ?? 0) / 1000) * fps);
  const se = sb.se;
  return (
    <Sequence from={from} layout="none">
      {se ? <Audio src={staticFile((card.fontScale ?? 1) > 1 ? se.punch : se.card)} volume={se.volume * (isTop ? 0.5 : 1)} /> : null}
      {card.voice ? <Audio src={staticFile(card.voice)} /> : null}
    </Sequence>
  );
};

// 「外国人「…」日本人「…」」型の解説ショート（参考動画の抽象構造を独自台本・許諾素材で再構築）
export const TrendShort: React.FC<TrendShortProps> = ({ storyboard: sb, fps }) => {
  const { durationInFrames } = useVideoConfig();
  const timeline = toFrameTimeline(withTimes(sb), fps ?? sb.fps);
  const bgm = sb.bgm;
  const bgmVolume = (f: number) =>
    interpolate(f, [0, 8, durationInFrames - 40, durationInFrames], [0, bgm?.volume ?? 0, bgm?.volume ?? 0, 0], {
      extrapolateLeft: "clamp", extrapolateRight: "clamp",
    });
  return (
    <AbsoluteFill>
      <SunburstRotatingBg {...sb.background} />
      <Series>
        {timeline.cuts.map((c) => (
          <Series.Sequence key={c.id} durationInFrames={c.durationInFrames} name={`${c.id} ${c.beat}`}>
            <Photo cut={c} dir={sb.illustrations_dir} durationInFrames={c.durationInFrames} />
            {c.bottom?.length ? <BottomStack cards={c.bottom} /> : null}
            <TopCard card={c.top} />
            <CardAudio card={c.top} sb={sb} isTop />
            {(c.bottom ?? []).map((b, i) => <CardAudio key={i} card={b} sb={sb} isTop={false} />)}
          </Series.Sequence>
        ))}
      </Series>
      {bgm ? <Audio src={staticFile(`bgm/${bgm.file}`)} volume={bgmVolume} loop /> : null}
    </AbsoluteFill>
  );
};
