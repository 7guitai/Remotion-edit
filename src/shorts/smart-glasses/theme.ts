import { staticFile } from "remotion";
import { buildTimeline, Line } from "../common/timeline";
import script from "./script.json";
import timing from "./timing.json";

export { FONT, SHADOW, text } from "../common/theme";

// 白ベース＋薄い緑。ガジェット比較らしく、型ごとの色（カメラ型＝緑、HUD型＝青緑、XR型＝灰）を差し色に
export const C = {
  bg: "#f6faf8",
  ice: "#ffffff",
  ink: "#1b2521",
  sub: "#5a6a63",
  line: "#e0ece6",
  white: "#ffffff",
  deep: "#1f3b32",
  green: "#2e9c62",
  mint: "#8fd6a8",
  pale: "#e7f5ec",
  light: "#bdf2cf",
  teal: "#2a8fa0",
  red: "#e5484d",
  amber: "#e0a63a",
  gray: "#8c9a93",
};
export const GRAD = `linear-gradient(90deg, ${C.green}, #43b07c 55%, ${C.mint})`;
export const ASSET = (p: string) => staticFile(`shorts/smart-glasses/${p}`);

export type Scene = {
  type: "hook" | "warning" | "agenda" | "types" | "rule" | "table" | "model" | "pitfall" | "chart" | "verdict" | "summary";
  chapter: string;
  events?: { month: string; name: string; sub: string; at: number }[];
  promises?: string[];
  types?: { no: number; name: string; rep: string; has: string[]; no_: string; use: string; at: number }[];
  model?: string;
  no?: number;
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
export const TIMELINE = buildTimeline(SCRIPT.scenes, TIMING, { chapterBreak: 42 });
export const CHAPTERS = [...new Set(SCRIPT.scenes.map((s) => s.chapter))];

// 機種データ（2026年11月時点・出典は概要欄）
export const MODELS: Record<
  string,
  { name: string; kind: string; kindColor: string; price: string; weight: string; battery: string; feature: string; facts: { k: string; v: string; at: number }[]; frame: "wayfarer" | "round" | "slim" }
> = {
  rayban: {
    name: "Ray-Ban Meta（Gen 3）",
    kind: "カメラ＆音声AI型",
    kindColor: C.green,
    price: "78,980円〜",
    weight: "約50g",
    battery: "最大9時間",
    feature: "3K撮影・6マイク・定番デザイン",
    frame: "wayfarer",
    facts: [
      { k: "発売", v: "2026年9月24日", at: 1 },
      { k: "デザイン", v: "Wayfarer・Aviator・Zena", at: 3 },
      { k: "カメラ", v: "1,200万画素・3K/30fps", at: 4 },
      { k: "電池", v: "最大9時間（前世代＋1時間）", at: 5 },
      { k: "操作", v: "6マイク・アクションボタン", at: 6 },
      { k: "翻訳", v: "日本語のライブ翻訳に対応", at: 7 },
    ],
  },
  metaglasses: {
    name: "Meta Glasses",
    kind: "カメラ＆音声AI型",
    kindColor: C.green,
    price: "50,600円〜",
    weight: "軽量設計",
    battery: "—",
    feature: "5万円台から試せる入門機",
    frame: "round",
    facts: [
      { k: "発売", v: "2026年8月26日", at: 1 },
      { k: "価格", v: "税込 50,600円から", at: 2 },
      { k: "買える場所", v: "一部のソフトバンクショップ", at: 3 },
      { k: "向いている人", v: "ブランドにこだわらない人", at: 5 },
    ],
  },
  even: {
    name: "Even Realities G2",
    kind: "HUD 文字表示型",
    kindColor: C.teal,
    price: "99,800円〜",
    weight: "日常メガネ級",
    battery: "—",
    feature: "必要な時だけ視界に文字",
    frame: "slim",
    facts: [
      { k: "カメラ", v: "なし（文字表示に特化）", at: 1 },
      { k: "表示", v: "普段は透明・必要な時だけ", at: 2 },
      { k: "操作", v: "別売りの指輪 Even R1", at: 4 },
      { k: "価格", v: "税込 99,800円から", at: 7 },
    ],
  },
  sabera: {
    name: "SABERA",
    kind: "国産スマートグラス",
    kindColor: C.amber,
    price: "99,990円",
    weight: "約40g",
    battery: "最大12時間",
    feature: "鯖江発・国産・軽量",
    frame: "round",
    facts: [
      { k: "開発", v: "福井県鯖江市の3社が共同開発", at: 1 },
      { k: "Makuake", v: "1億9,291万円・2,743人", at: 2 },
      { k: "重さ", v: "約40g", at: 4 },
      { k: "電池", v: "標準8時間・最大12時間", at: 4 },
    ],
  },
};

export const MODEL_ORDER = ["rayban", "metaglasses", "even", "sabera"];

export const PITFALLS = [
  { t: "「レンズに映像が映る」という誤解", s: "Ray-Ban Meta・Meta Glasses には画面がない" },
  { t: "重さと度付きレンズのコスト", s: "約50g・総額は8〜10万円台になりやすい" },
  { t: "日本での AI 機能の制限", s: "カメラで見て答えるライブAIは英語のみ" },
  { t: "音声操作の恥ずかしさ", s: "「Hey Meta」は静かな場所だと言いにくい" },
  { t: "プライバシーと撮影マナー", s: "録画中は LED が光る・場所を選ぶ" },
];
