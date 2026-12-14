import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  AnatomyBoxData,
  CompareStackData,
  PioneerProfileData,
  SceneItem,
  SequenceDiagramData,
  SummaryTableData,
  TitleCoverData,
  TopologyFlowData,
  VideoBrief,
} from "./types";
import { ensureFontsLoaded } from "./fonts";
import { PaperCanvas } from "./components/PaperCanvas";
import { SceneHeader, SubtitleBox } from "./components/SceneChrome";
import { TitleCover } from "./templates/TitleCover";
import { TopologyFlow } from "./templates/TopologyFlow";
import { CompareStack } from "./templates/CompareStack";
import { SequenceDiagram } from "./templates/SequenceDiagram";
import { AnatomyBox } from "./templates/AnatomyBox";
import { PioneerProfile } from "./templates/PioneerProfile";
import { SummaryTable } from "./templates/SummaryTable";
import { ArrayStrip, ArrayStripData, SearchHook, SearchHookData, NumeralCompare, NumeralCompareData, BruteCount, BruteCountData, BigStatement, BigStatementData, StepTrace, StepTraceData, Timeline, TimelineData } from "./templates/ChunkTemplates";
import { TreeDiagram, TreeDiagramData } from "./templates/TreeDiagram";

const SceneContent: React.FC<{ scene: SceneItem }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const dur = scene.durationFrames;

  // 6-frame enter fade+slide (translateY 10->0), 5-frame exit fade
  const enterOpacity = interpolate(frame, [0, 6], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitOpacity = interpolate(frame, [Math.max(6, dur - 5), dur], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const enterY = interpolate(frame, [0, 6], [10, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const renderTemplate = () => {
    switch (scene.template) {
      case "TitleCover":
        return (
          <TitleCover
            data={scene.data as TitleCoverData}
            beat2Frame={scene.beat2Frame}
            narration={scene.narration}
          />
        );
      case "TopologyFlow":
        return (
          <TopologyFlow
            data={scene.data as TopologyFlowData}
            beat2Frame={scene.beat2Frame}
          />
        );
      case "CompareStack":
        return (
          <CompareStack
            data={scene.data as CompareStackData}
            beat2Frame={scene.beat2Frame}
            narration={scene.narration}
          />
        );
      case "SequenceDiagram":
        return (
          <SequenceDiagram
            data={scene.data as SequenceDiagramData}
            beat2Frame={scene.beat2Frame}
          />
        );
      case "AnatomyBox":
        return (
          <AnatomyBox
            data={scene.data as AnatomyBoxData}
            beat2Frame={scene.beat2Frame}
            narration={scene.narration}
          />
        );
      case "PioneerProfile":
        return (
          <PioneerProfile
            data={scene.data as PioneerProfileData}
            beat2Frame={scene.beat2Frame}
            narration={scene.narration}
          />
        );
      case "SummaryTable":
        return (
          <SummaryTable
            data={scene.data as SummaryTableData}
            beat2Frame={scene.beat2Frame}
            narration={scene.narration}
          />
        );
      case "BigStatement":
        return <BigStatement data={scene.data as unknown as BigStatementData} narration={scene.narration} />;
      case "Timeline":
        return <Timeline data={scene.data as unknown as TimelineData} narration={scene.narration} />;
      case "TreeDiagram":
        return <TreeDiagram data={scene.data as unknown as TreeDiagramData} narration={scene.narration} />;
      case "ArrayStrip":
        return <ArrayStrip data={scene.data as unknown as ArrayStripData} narration={scene.narration} />;
      case "SearchHook":
        return <SearchHook data={scene.data as unknown as SearchHookData} narration={scene.narration} />;
      case "NumeralCompare":
        return <NumeralCompare data={scene.data as unknown as NumeralCompareData} narration={scene.narration} />;
      case "BruteCount":
        return <BruteCount data={scene.data as unknown as BruteCountData} narration={scene.narration} dur={scene.durationFrames} />;
      case "StepTrace":
        return <StepTrace data={scene.data as unknown as StepTraceData} narration={scene.narration} />;
    }
  };

  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          inset: 0,
          opacity: enterOpacity * exitOpacity,
          transform: `translateY(${enterY}px)`,
        }}
      >
        <SceneHeader chapter={scene.chapter} heading={scene.heading} />
        {renderTemplate()}
      </div>

      {/* Subtitles stay crisp without vertical slide */}
      <SubtitleBox narration={scene.narration} />

      {/* Scene entry SFX */}
      {scene.sfx && (
        <Sequence from={0} durationInFrames={35}>
          <Audio src={staticFile(`sfx/${scene.sfx}.mp3`)} volume={(scene as any).sfxVolume ?? 0.32} />
        </Sequence>
      )}

      {/* Chunk-synced Narration Audio */}
      {scene.narration.map((chunk, idx) =>
        chunk.audioFile ? (
          <Sequence
            key={idx}
            from={chunk.startFrame}
            durationInFrames={chunk.durationFrames}
          >
            <Audio src={staticFile(chunk.audioFile)} volume={1.0} />
          </Sequence>
        ) : null
      )}
    </AbsoluteFill>
  );
};

export const PaperTechVideo: React.FC<{ brief: VideoBrief }> = ({ brief }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const [handle] = useState(() => delayRender("Loading fonts"));

  useEffect(() => {
    ensureFontsLoaded()
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);

  const bgmBaseVol = brief.bgmVolume ?? 0.045;
  const fadeInFrames = Math.round(fps * 1.0); // 1.0s fade-in
  const fadeOutFrames = Math.round(fps * 1.5); // 1.5s fade-out

  return (
    <AbsoluteFill>
      {/* Static PaperCanvas across all scenes */}
      <PaperCanvas />

      {/* BGM with 1.0s fade-in and 1.5s fade-out */}
      {brief.bgmFile && (
        <Audio
          src={staticFile(brief.bgmFile)}
          loop
          volume={(f) => {
            const fadeIn = interpolate(f, [0, fadeInFrames], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const fadeOut = interpolate(
              f,
              [Math.max(fadeInFrames, durationInFrames - fadeOutFrames), durationInFrames],
              [1, 0],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            );
            return bgmBaseVol * fadeIn * fadeOut;
          }}
        />
      )}

      {/* Scenes */}
      {brief.scenes.map((scene) => (
        <Sequence
          key={scene.id}
          from={scene.startFrame}
          durationInFrames={scene.durationFrames}
        >
          <SceneContent scene={scene} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
