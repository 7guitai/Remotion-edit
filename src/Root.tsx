import React from "react";
import { Composition } from "remotion";
import { EPISODES } from "./episodes";
import {
  calculateReferenceDemoMetadata,
  DEMO_PLAN,
  ReferenceDemo,
} from "./reference-presets/demo/ReferenceDemo";
import konjacShort from "./reference-presets/shorts2ch/konjac-short.timed.json";
import { calculateTwoChShortMetadata, TwoChShort } from "./reference-presets/shorts2ch/TwoChShort";
import type { ShortStoryboard } from "./reference-presets/shorts2ch/types";
import { calculateMetadata, FPS } from "./slides";
import { Video } from "./Video";

// src/episodes/*.json の1ファイル＝1本の動画（コンポジションIDはエピソードの id）
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {EPISODES.map((ep) => (
        <Composition
          key={ep.id}
          id={ep.id}
          component={Video}
          // 実際の長さは音声ファイルの長さから calculateMetadata で決まる
          durationInFrames={FPS}
          fps={FPS}
          width={1920}
          height={1080}
          defaultProps={{ episodeId: ep.id, slides: [] }}
          calculateMetadata={calculateMetadata}
        />
      ))}
      {/* 参考動画の演出分析から作るデモ（既存エピソードとは独立。docs/video-reference 参照） */}
      <Composition
        id="reference-demo"
        component={ReferenceDemo}
        durationInFrames={DEMO_PLAN.total_frames}
        fps={DEMO_PLAN.fps}
        width={DEMO_PLAN.width}
        height={DEMO_PLAN.height}
        defaultProps={{ plan: DEMO_PLAN }}
        calculateMetadata={calculateReferenceDemoMetadata}
      />
      {/* 参考動画 ye7ufNgKvhE の抽象構造（2ch 風対比型）を独自台本で再構築したショート */}
      <Composition
        id="konjac-short"
        component={TwoChShort}
        durationInFrames={1767}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ storyboard: konjacShort as ShortStoryboard }}
        calculateMetadata={calculateTwoChShortMetadata}
      />
    </>
  );
};
