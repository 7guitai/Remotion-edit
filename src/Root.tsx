import React from "react";
import { Composition } from "remotion";
import { EPISODES } from "./episodes";
import {
  calculateReferenceDemoMetadata,
  DEMO_PLAN,
  ReferenceDemo,
} from "./reference-presets/demo/ReferenceDemo";
import tkgShort from "./reference-presets/trend/tkg-short.timed.json";
import { calculateTrendShortMetadata, TrendShort } from "./reference-presets/trend/TrendShort";
import type { TrendStoryboard } from "./reference-presets/trend/types";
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
      {/* 参考動画 ye7ufNgKvhE の抽象構造（話者「台詞」形式の対比型ショート）を独自台本・フリー写真で再構築 */}
      <Composition
        id="tkg-short"
        component={TrendShort}
        durationInFrames={1632}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ storyboard: tkgShort as TrendStoryboard }}
        calculateMetadata={calculateTrendShortMetadata}
      />
    </>
  );
};
