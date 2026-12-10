import React from "react";
import { Composition } from "remotion";
import { EPISODES } from "./episodes";
import { StoryVideo } from "./StoryVideo";
import { calculateMetadata } from "./timing";
import { FPS } from "./theme";

// src/episodes/*.json の1本＝1コンポジション（ID はエピソードの id）。縦型 1080×1920・30fps
export const RemotionRoot: React.FC = () => (
  <>
    {EPISODES.map((ep) => (
      <Composition
        key={ep.id}
        id={ep.id}
        component={StoryVideo}
        durationInFrames={ep.fps ?? FPS}
        fps={ep.fps ?? FPS}
        width={1080}
        height={1920}
        defaultProps={{ episodeId: ep.id, cuts: [], muteBgm: false }}
        calculateMetadata={calculateMetadata}
      />
    ))}
  </>
);
