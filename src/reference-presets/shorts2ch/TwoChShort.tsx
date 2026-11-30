import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Series, useVideoConfig } from "remotion";
import { toFrameTimeline } from "../timeline";
import { CenterPhotoFrame } from "./CenterPhotoFrame";
import { FramedCard } from "./FramedCard";
import { Illustration } from "./Illustrations";
import { LAYOUT } from "./layout";
import { SunburstRotatingBg } from "./SunburstRotatingBg";
import { TsukkomiStack } from "./TsukkomiStack";
import type { ShortStoryboard } from "./types";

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

const TopCard: React.FC<{ cut: ShortStoryboard["cuts"][number] }> = ({ cut }) => {
  const { width, height } = useVideoConfig();
  const w = LAYOUT.photoWidth * width;
  return (
    <div style={{ position: "absolute", top: LAYOUT.topCardTop * height, left: (width - w) / 2, width: w }}>
      <FramedCard text={cut.top.text} role={cut.top.role} enterFrom={cut.top.enter ?? "left"} delayMs={cut.top.delay_ms ?? 0}
        fontScale={cut.top.fontScale} />
    </div>
  );
};

// 回転サンバースト背景＋中央画像枠＋上下の役割色カード（参考動画の抽象構造を独自台本で再構築）
export const TwoChShort: React.FC<TwoChShortProps> = ({ storyboard, fps }) => {
  const timeline = toFrameTimeline(withTimes(storyboard), fps ?? storyboard.fps);
  const bg = storyboard.background;
  return (
    <AbsoluteFill>
      <SunburstRotatingBg rayCount={bg.rayCount} colorA={bg.colorA} colorB={bg.colorB} degPerSec={bg.degPerSec} />
      <Series>
        {timeline.cuts.map((c) => (
          <Series.Sequence key={c.id} durationInFrames={c.durationInFrames} name={`${c.id} ${c.beat}`}>
            <CenterPhotoFrame caption={c.caption}>
              <Illustration name={c.visual} />
            </CenterPhotoFrame>
            <TopCard cut={c} />
            {c.bottom?.length ? <TsukkomiStack items={c.bottom} /> : null}
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};
