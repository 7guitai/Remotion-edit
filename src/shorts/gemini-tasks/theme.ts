import { staticFile } from "remotion";
import { ShotMeta } from "../common/ShotFrame";
import { buildTimeline, Line } from "../common/timeline";
import script from "./script.json";
import shots from "./shots.json";
import timing from "./timing.json";

export { FONT, SHADOW, text } from "../common/theme";

// 白ベース＋薄い緑。Gemini らしさは「きらめき」マークと淡い青紫の差し色で
export const C = {
  bg: "#f6faf7",
  ice: "#ffffff",
  ink: "#1c2621",
  sub: "#5b6b63",
  line: "#e1ece5",
  white: "#ffffff",
  deep: "#1f3a2f",
  green: "#2e9c62",
  mint: "#8fd6a8",
  pale: "#e8f6ed",
  light: "#bdf2cf",
  violet: "#7b8cf0",
  red: "#e5484d",
  gray: "#8c9a92",
};
export const GRAD = `linear-gradient(90deg, ${C.green}, #43b07c 55%, ${C.mint})`;
export const ASSET = (p: string) => staticFile(`shorts/gemini-tasks/${p}`);

export type Scene = { type: "hook" | "news" | "diff" | "how" | "examples" | "limits" | "summary"; chapter: string; lines: Line[] };

export const SCRIPT = script as unknown as {
  id: string;
  title: string;
  header: { kicker: string; title: string; badge: string };
  bgm: { file: string; title: string; credit: string; url: string };
  scenes: Scene[];
};
export const SHOTS = shots as Record<string, ShotMeta>;
export const TIMING = timing as number[];
export const TIMELINE = buildTimeline(SCRIPT.scenes, TIMING);
export const CHAPTERS = [...new Set(SCRIPT.scenes.map((s) => s.chapter))];
