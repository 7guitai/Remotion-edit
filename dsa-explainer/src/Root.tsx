import React from "react";
import { Composition, Still } from "remotion";
import { PaperTechVideo } from "./PaperTechVideo";
import { PaperTechThumb } from "./PaperTechThumb";
import { VideoBrief } from "./types";

const defaultBrief: VideoBrief = {
  id: "placeholder",
  title: "Paper Tech Studio",
  fps: 30,
  width: 1920,
  height: 1080,
  speakerId: 13,
  speedScale: 1.12,
  totalFrames: 90,
  thumbnail: {
    badge: "60秒 図解",
    topTitle: "データベースが速い理由",
    subTitle: "フルスキャンからB-Treeまで",
    leftIcons: ["disk", "db"],
    leftLabels: ["全件探索", "B-Tree"],
    arrowLabel: "索引",
    kpiLabel: "100万件の検索回数",
    kpiBefore: "100万回",
    kpiAfter: "3回",
    kpiFootnote: "木の深さだけで即到達",
  },
  scenes: [],
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PaperTechVideo"
        component={PaperTechVideo}
        durationInFrames={90}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ brief: defaultBrief }}
        calculateMetadata={({ props }) => ({
          durationInFrames: Math.max(30, props.brief.totalFrames || 90),
          fps: props.brief.fps || 30,
          width: props.brief.width || 1920,
          height: props.brief.height || 1080,
        })}
      />
      <Still
        id="PaperTechThumb"
        component={PaperTechThumb}
        width={1920}
        height={1080}
        defaultProps={{ brief: defaultBrief }}
      />
    </>
  );
};
