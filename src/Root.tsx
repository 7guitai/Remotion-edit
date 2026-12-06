import React from "react";
import { Composition } from "remotion";
import { EPISODES } from "./episodes";
import { calculateMetadata, FPS } from "./slides";
import { Video } from "./Video";
import { SampleVideo } from "./portfolio/SampleVideo";
import { calculateSampleMetadata } from "./portfolio/timing";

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
      {/* 応募用サンプル（静止画＋字幕＋ナレーションの解説動画） */}
      <Composition
        id="sample-72rule"
        component={SampleVideo}
        durationInFrames={FPS}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ lines: [], scenes: [] }}
        calculateMetadata={calculateSampleMetadata}
      />
    </>
  );
};
