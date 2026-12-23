export type AccentTone = "peach" | "sky" | "mint" | "neutral";

export type NodeIconType =
  | "client"
  | "browser"
  | "switch"
  | "router"
  | "cloud"
  | "server"
  | "db"
  | "cache"
  | "lb"
  | "cdn"
  | "disk";

export interface NarrationChunk {
  text: string;
  speech?: string;
  audioFile?: string;
  startFrame: number;
  durationFrames: number;
}

export interface TitleCoverData {
  eyebrow: string;
  title: string;
  subtitle: string;
  badges: string[];
}

export interface TopologyNode {
  id: string;
  icon: NodeIconType;
  label: string;
  sublabel?: string;
  x: number;
  y: number;
  tone?: AccentTone;
  beat?: 1 | 2;
}

export interface TopologyEdge {
  from: string;
  to: string;
  label?: string;
  sublabel?: string;
  dashed?: boolean;
  tone?: AccentTone;
  packet?: boolean;
  beat?: 1 | 2;
  curveY?: number;
}

export interface TopologyGroup {
  label: string;
  x: number;
  y: number;
  w: number;
  h: number;
  tone?: AccentTone;
  beat?: 1 | 2;
}

export interface TopologyFlowData {
  nodes: TopologyNode[];
  edges: TopologyEdge[];
  groups?: TopologyGroup[];
  thoughtBubble?: {
    text: string;
    x: number;
    y: number;
    beat?: 1 | 2;
  };
  callout?: {
    text: string;
    tone?: AccentTone;
    beat?: 1 | 2;
  };
}

export interface CompareStackCard {
  badge?: string;
  title: string;
  subtitle?: string;
  points: string[];
  metric?: string;
  tone: AccentTone;
  cornerTag?: string;
  beat?: 1 | 2;
}

export interface CompareStackData {
  cards: CompareStackCard[];
  takeaway?: {
    text: string;
    tone?: AccentTone;
  };
}

export interface SequenceStep {
  from: "left" | "right";
  to: "left" | "right";
  label: string;
  sublabel?: string;
  tone?: AccentTone;
  dashed?: boolean;
  beat?: 1 | 2;
}

export interface SequenceDiagramData {
  leftActor: { label: string; sublabel?: string; icon: NodeIconType; tone?: AccentTone };
  rightActor: { label: string; sublabel?: string; icon: NodeIconType; tone?: AccentTone };
  phaseLabel?: string;
  phaseTone?: AccentTone;
  steps: SequenceStep[];
  statusNote?: {
    text: string;
    tone?: AccentTone;
  };
}

export interface AnatomySegment {
  label: string;
  sublabel?: string;
  weight?: number;
  tone: AccentTone;
  beat?: 1 | 2;
}

export interface AnatomyBranch {
  label: string;
  sublabel?: string;
  metric?: string;
  tone: AccentTone;
  beat?: 1 | 2;
}

export interface AnatomyBoxData {
  mode: "segments" | "branchTree";
  rootLabel?: string;
  rootSublabel?: string;
  rootTone?: AccentTone;
  segments?: AnatomySegment[];
  branches?: AnatomyBranch[];
  caption?: string;
  metricPill?: string;
}

export interface PioneerProfileData {
  bulletsAt?: number[];
  icon?: "gears" | "grid" | "plug";
  iconAt?: number;
  yearBadge: string;
  name: string;
  role: string;
  bullets: string[];
  diagramType: "btree_diagram" | "cdn_map" | "none" | "artifact";
  artifact?: { lines: string[]; at?: number[] };
  diagramCaption: string;
  tone?: AccentTone;
}

export interface SummaryTableRow {
  problem: string;
  mechanism: string;
  effect: string;
  tone?: AccentTone;
}

export interface SummaryTableData {
  columns: [string, string, string];
  rows: SummaryTableRow[];
  rowsAt?: number[];
  pillAt?: number;
  synthesisPill: string;
}

export type SceneTemplateType =
  | "TitleCover"
  | "TopologyFlow"
  | "CompareStack"
  | "SequenceDiagram"
  | "AnatomyBox"
  | "PioneerProfile"
  | "SummaryTable"
  | "BigStatement"
  | "Timeline"
  | "StepTrace"
  | "BruteCount"
  | "SearchHook"
  | "NumeralCompare"
  | "ArrayStrip"
  | "TreeDiagram";

export interface SceneItem {
  id: string;
  template: SceneTemplateType;
  chapter?: string;
  heading?: string;
  sfx?: "page" | "pin" | "pon" | "switch";
  startFrame: number;
  durationFrames: number;
  beat2Frame: number;
  narration: NarrationChunk[];
  data:
    | TitleCoverData
    | TopologyFlowData
    | CompareStackData
    | SequenceDiagramData
    | AnatomyBoxData
    | PioneerProfileData
    | SummaryTableData
    | Record<string, unknown>;
}

export interface ThumbConfig {
  badge: string;
  topTitle: string;
  subTitle: string;
  leftIcons: [NodeIconType, NodeIconType];
  leftLabels: [string, string];
  arrowLabel: string;
  kpiLabel: string;
  kpiBefore: string;
  kpiAfter: string;
  kpiFootnote: string;
}

export interface VideoBrief {
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  speakerId: number;
  speedScale: number;
  bgmFile?: string;
  bgmVolume?: number;
  totalFrames: number;
  thumbnail: ThumbConfig;
  scenes: SceneItem[];
}
