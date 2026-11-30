import { staticFile } from "remotion";
import { ShotMeta } from "../common/ShotFrame";
import { buildTimeline, Line } from "../common/timeline";
import script from "./script.json";
import shots from "./shots.json";
import timing from "./timing.json";

export { FONT, SHADOW, text } from "../common/theme";

// 横動画（1920×1080）
export const W_VIDEO = 1920;
export const H_VIDEO = 1080;

// 白ベース＋薄い緑。Codex（ターミナル）らしさは、黒いターミナルとモノスペース文字で出す
export const C = {
  bg: "#f6faf7",
  ice: "#ffffff",
  ink: "#1b2420",
  sub: "#5a6a62",
  line: "#e1ece5",
  white: "#ffffff",
  deep: "#1f3a2f", // テロップ枠
  term: "#121614", // ターミナル
  green: "#2e9c62", // メインの緑
  mint: "#8fd6a8",
  pale: "#e7f6ec", // ごく薄い緑（カード背景）
  light: "#b4f0c9", // 暗色の上での強調
  red: "#e5484d",
  gray: "#8c9a92",
};
export const GRAD = `linear-gradient(90deg, ${C.green}, #43b07c 55%, ${C.mint})`;
export const MONO = "'DejaVu Sans Mono', 'Menlo', monospace";

export const ASSET = (p: string) => staticFile(`shorts/codex-wide/${p}`);

export type Scene = {
  type: "hook" | "pain" | "what" | "surfaces" | "cli" | "cloud" | "safety" | "agentsmd" | "price" | "who" | "summary";
  chapter: string;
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
// 章の切れ目に 1.4 秒のアイキャッチ（無音）を入れる
export const EYECATCH_FRAMES = 42;
export const TIMELINE = buildTimeline(SCRIPT.scenes, TIMING, { chapterBreak: EYECATCH_FRAMES });
export const CHAPTERS = [...new Set(SCRIPT.scenes.map((s) => s.chapter))];
