import { staticFile } from "remotion";
import { ShotMeta } from "../common/ShotFrame";
import { buildTimeline, Line } from "../common/timeline";
import script from "./script.json";
import shots from "./shots.json";
import timing from "./timing.json";

export { FONT, SHADOW, text } from "../common/theme";

// 横動画（1920×1080）・本番。白ベース＋薄い緑、ターミナルは黒
export const C = {
  bg: "#f6faf7",
  ice: "#ffffff",
  ink: "#1b2420",
  sub: "#5a6a62",
  line: "#e1ece5",
  white: "#ffffff",
  deep: "#1f3a2f",
  term: "#121614",
  green: "#2e9c62",
  mint: "#8fd6a8",
  pale: "#e7f6ec",
  light: "#b4f0c9",
  red: "#e5484d",
  gray: "#8c9a92",
};
export const GRAD = `linear-gradient(90deg, ${C.green}, #43b07c 55%, ${C.mint})`;
export const MONO = "'DejaVu Sans Mono', 'Menlo', monospace";

export const ASSET = (p: string) => staticFile(`shorts/codex-guide/${p}`);

type Item = { icon?: string; kicker?: string; title: string; sub?: string; at: number };

export type Scene = {
  type: "hook" | "agenda" | "compare" | "cards" | "terminal" | "splash" | "safety" | "agentsmd" | "cloud" | "review" | "price" | "summary";
  chapter: string;
  title?: string;
  promises?: string[];
  left?: { title: string; color: string; items: string[] };
  right?: { title: string; color: string; items: string[] };
  rightAt?: number;
  rightFrac?: number;
  cols?: number;
  mono?: boolean;
  numbered?: boolean;
  items?: Item[];
  window?: string;
  termLines?: { t: string; c?: string; at: number }[];
  side?: { title: string; body: string; at: number }[];
  steps?: { label: string; at: number; box: [number, number, number, number] }[];
  lines: Line[];
};

export const SCRIPT = script as unknown as {
  id: string;
  title: string;
  header: { kicker: string; title: string; badge: string };
  bgm: { file: string; title: string; credit: string; url: string };
  scenes: Scene[];
};

export const SHOTS = shots as Record<string, ShotMeta>;
export const TIMING = timing as number[];
// 章の切れ目に 1.4 秒のアイキャッチ（無音）
export const TIMELINE = buildTimeline(SCRIPT.scenes, TIMING, { chapterBreak: 42 });
export const CHAPTERS = [...new Set(SCRIPT.scenes.map((s) => s.chapter))];
