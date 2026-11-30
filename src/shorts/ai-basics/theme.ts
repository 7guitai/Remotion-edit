import { staticFile } from "remotion";
import { buildTimeline, Line } from "../common/timeline";
import script from "./script.json";
import timing from "./timing.json";

export { FONT, SHADOW, text } from "../common/theme";

// 白ベース＋薄い緑。「入門・ノート」らしさとして、罫線とレモン色のマーカーを差し色に
export const C = {
  bg: "#f7fbf8",
  ice: "#ffffff",
  ink: "#1d2622",
  sub: "#5b6b63",
  line: "#e2ede6",
  white: "#ffffff",
  deep: "#22402f",
  green: "#2e9c62",
  mint: "#8fd6a8",
  pale: "#e8f6ed",
  light: "#bdf2cf",
  lemon: "#fff1a8", // マーカー
  red: "#e5484d",
  gray: "#8c9a92",
};
export const GRAD = `linear-gradient(90deg, ${C.green}, #43b07c 55%, ${C.mint})`;

export const ASSET = (p: string) => staticFile(`shorts/ai-basics/${p}`);

type Item = { icon?: string; kicker?: string; title: string; sub?: string; at: number };

export type Scene = {
  type: "hook" | "agenda" | "compare" | "predict" | "cards" | "services" | "cautions" | "myths" | "chat" | "steps" | "future" | "summary";
  chapter: string;
  title?: string;
  promises?: string[];
  left?: { title: string; color: string; items: string[] };
  right?: { title: string; color: string; items: string[] };
  rightAt?: number;
  cols?: number;
  numbered?: boolean;
  items?: Item[];
  prompt?: string;
  candidates?: { w: string; p: number }[];
  services?: { icon?: string; letter?: string; color: string; name: string; maker: string; at: number }[];
  bad?: string;
  badReply?: string;
  good?: string;
  goodReply?: string;
  steps?: { title: string; sub: string; at: number }[];
  examples?: string[];
  points?: string[];
  myths?: { q: string; a: string; at: number }[];
  stages?: { t: string; s: string; at: number }[];
  lines: Line[];
};

export const SCRIPT = script as unknown as {
  id: string;
  title: string;
  header: { kicker: string; title: string; badge: string };
  bgm: { file: string; title: string; credit: string; url: string };
  scenes: Scene[];
};

export const TIMING = timing as number[];
// 章の切れ目に 1.4 秒のアイキャッチ（無音）
export const TIMELINE = buildTimeline(SCRIPT.scenes, TIMING, { chapterBreak: 42 });
export const CHAPTERS = [...new Set(SCRIPT.scenes.map((s) => s.chapter))];
