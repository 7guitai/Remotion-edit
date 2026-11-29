import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Series } from "remotion";
import { EnterExit } from "../EnterExit";
import { EmotionMark } from "../EmotionMark";
import { MotionLayer } from "../MotionLayer";
import { Subtitle } from "../Subtitle";
import { TitleBand } from "../TitleBand";
import { toFrameTimeline } from "../timeline";
import type { ReferencePlan } from "../types";
import { Backdrop } from "./Backdrop";
import demoPlan from "./demo-plan.json";

export type ReferenceDemoProps = { plan: ReferencePlan; fps?: number };

export const DEMO_PLAN = demoPlan as ReferencePlan;

// plan の ms から、実際の fps で整数フレームを作り直す（30/60fps で同じ秒数）
export const calculateReferenceDemoMetadata: CalculateMetadataFunction<ReferenceDemoProps> = ({ props }) => {
  const fps = props.fps ?? props.plan.fps;
  const { totalFrames } = toFrameTimeline(props.plan.cuts, fps);
  return { durationInFrames: totalFrames, fps, width: props.plan.width, height: props.plan.height };
};

// 分析で得た抽象演出（テンポ・ズーム・パン）＋独自台本で作るデモ。参考動画の素材は使わない。
export const ReferenceDemo: React.FC<ReferenceDemoProps> = ({ plan, fps }) => {
  const timeline = toFrameTimeline(plan.cuts, fps ?? plan.fps);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Series>
        {timeline.cuts.map((c) => (
          <Series.Sequence key={c.id} durationInFrames={c.durationInFrames} name={c.id}>
            <MotionLayer motion={c.motion} durationInFrames={c.durationInFrames} shake={c.shake}>
              <Backdrop palette={c.palette} />
            </MotionLayer>
            {c.title ? <TitleBand text={c.title} /> : null}
            {c.mark ? <EmotionMark mark={c.mark} x={0.72} y={0.33} /> : null}
            <EnterExit enter={c.enter} durationInFrames={c.durationInFrames} delayFrames={2}>
              <Subtitle text={c.text} style={plan.subtitle_style} />
            </EnterExit>
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};
