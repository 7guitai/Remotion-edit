import React from "react";
import { AbsoluteFill, Audio, CalculateMetadataFunction, interpolate, Sequence, Series, staticFile, useVideoConfig } from "remotion";
import { toFrameTimeline } from "../timeline";
import { CenterPhotoFrame } from "./CenterPhotoFrame";
import { FramedCard } from "./FramedCard";
import { ImageVisual } from "./ImageVisual";
import { Illustration } from "./Illustrations";
import { LAYOUT } from "./layout";
import { SunburstRotatingBg } from "./SunburstRotatingBg";
import { TsukkomiStack } from "./TsukkomiStack";
import type { CardSpec, ShortCut, ShortStoryboard } from "./types";

export type TwoChShortProps = { storyboard: ShortStoryboard; fps?: number };

// 絵コンテの ms から累積して [start, end) を作り、実際の fps で整数フレーム化する
export const withTimes = (sb: ShortStoryboard) => {
  let cum = 0;
  return sb.cuts.map((c) => {
    const start_ms = cum;
    cum += c.duration_ms;
    return { ...c, start_ms, end_ms: cum };
  });
};

export const calculateTwoChShortMetadata: CalculateMetadataFunction<TwoChShortProps> = ({ props }) => {
  const fps = props.fps ?? props.storyboard.fps;
  const { totalFrames } = toFrameTimeline(withTimes(props.storyboard), fps);
  return { durationInFrames: totalFrames, fps, width: props.storyboard.width, height: props.storyboard.height };
};

const TopCard: React.FC<{ cut: ShortCut }> = ({ cut }) => {
  const { width, height } = useVideoConfig();
  const w = LAYOUT.photoWidth * width;
  return (
    <div style={{ position: "absolute", top: LAYOUT.topCardTop * height, left: (width - w) / 2, width: w }}>
      <FramedCard text={cut.top.text} role={cut.top.role} enterFrom={cut.top.enter ?? "left"} delayMs={cut.top.delay_ms ?? 0}
        fontScale={cut.top.fontScale} />
    </div>
  );
};

// カードの表示に合わせて、読み上げ音声と効果音を鳴らす
const CardAudio: React.FC<{ card: CardSpec; sb: ShortStoryboard; isTop: boolean }> = ({ card, sb, isTop }) => {
  const { fps } = useVideoConfig();
  const from = Math.round(((card.delay_ms ?? 0) / 1000) * fps);
  const se = sb.se;
  const seFile = se ? ((card.fontScale ?? 1) > 1 ? se.punch : se.card) : null;
  return (
    <Sequence from={from} layout="none">
      {seFile && !isTop ? <Audio src={staticFile(seFile)} volume={se!.volume} /> : null}
      {seFile && isTop ? <Audio src={staticFile(seFile)} volume={se!.volume * 0.6} /> : null}
      {card.voice ? <Audio src={staticFile(card.voice)} /> : null}
    </Sequence>
  );
};

// 回転サンバースト背景＋中央画像枠＋上下の役割色カード（参考動画の抽象構造を独自台本で再構築）
export const TwoChShort: React.FC<TwoChShortProps> = ({ storyboard, fps }) => {
  const { durationInFrames } = useVideoConfig();
  const timeline = toFrameTimeline(withTimes(storyboard), fps ?? storyboard.fps);
  const bg = storyboard.background;
  const dir = storyboard.illustrations_dir ?? "illustrations";
  const bgm = storyboard.bgm;
  const bgmVolume = (f: number) =>
    interpolate(f, [0, 10, durationInFrames - 45, durationInFrames], [0, bgm?.volume ?? 0, bgm?.volume ?? 0, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  return (
    <AbsoluteFill>
      <SunburstRotatingBg rayCount={bg.rayCount} colorA={bg.colorA} colorB={bg.colorB} degPerSec={bg.degPerSec} />
      <Series>
        {timeline.cuts.map((c) => (
          <Series.Sequence key={c.id} durationInFrames={c.durationInFrames} name={`${c.id} ${c.beat}`}>
            <CenterPhotoFrame caption={c.caption}>
              {typeof c.visual === "string" ? (
                <Illustration name={c.visual} />
              ) : (
                <ImageVisual spec={c.visual} cut={c} dir={dir} durationInFrames={c.durationInFrames} />
              )}
            </CenterPhotoFrame>
            <TopCard cut={c} />
            {c.bottom?.length ? <TsukkomiStack items={c.bottom} /> : null}
            <CardAudio card={c.top} sb={storyboard} isTop />
            {(c.bottom ?? []).map((b, i) => (
              <CardAudio key={i} card={b} sb={storyboard} isTop={false} />
            ))}
          </Series.Sequence>
        ))}
      </Series>
      {bgm ? <Audio src={staticFile(`bgm/${bgm.file}`)} volume={bgmVolume} loop /> : null}
    </AbsoluteFill>
  );
};
