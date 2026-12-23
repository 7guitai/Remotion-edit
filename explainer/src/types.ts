// タイムライン（scripts/build.py が episodes/<id>.json から作る）の型

export type Key = {
  at: number;
  reveal?: number;
  active?: number | number[] | null;
  mark?: string | null;
  focus?: number[] | null; // screen: [cx, cy, 倍率]（画像の0〜1座標）
  box?: number[] | null; // screen: 赤枠 [x, y, w, h]（0〜1）
  note?: string | null; // screen: 赤枠に付ける吹き出し
};

export type VisualSpec = {
  type: string;
  from: number; // 絶対フレーム
  to: number;
  keys: Key[]; // reveal / active の変化
  [k: string]: unknown;
};

export type Line = {
  from: number;
  dur: number;
  text: string; // 字幕（{語} で強調、\n で改行）
  pose: string;
  emote?: string | null; // 立ち絵が無いポーズの代わりの感情マーク
  mouth: string; // 1フレーム1文字 '0' | '1'
  visual: number | null; // scene.visuals の添字
  fx?: string | null; // shake / zoom / hop
  stamp?: string | null; // 画面に大きく押すスタンプ文字
  stampColor?: string | null;
  silent?: boolean; // 声なしの行（字幕は行の終わりですぐ消す）
};

export type IntroCard = {
  from: number;
  dur: number;
  text: string;
  sub?: string | null;
  pattern: 'sunburst' | 'stripes' | 'dots' | 'confetti' | 'zoom';
  color: string;
  textColor: string;
  pose: string;
  emote?: string | null;
  image?: string | null;
  clip?: string | null; // 小さな窓で流す動画（public/ 内）
  clipStart?: number; // 秒
  clipLabel?: string | null;
  clipPos?: string | null; // object-position（縦動画のどこを見せるか）
};

export type Scene = {
  template: 'intro' | 'title' | 'heading' | 'side' | 'bigtalk' | 'outro';
  from: number;
  dur: number;
  chapter?: {num: number; title: string} | null;
  theme?: string | null;
  lines: Line[];
  visuals: VisualSpec[];
  cards?: IntroCard[];
  num?: number;
  title?: string;
  sub?: string | null;
  bg?: string | null;
  next?: string | null;
};

export type Timeline = {
  id: string;
  title: string;
  channel: string;
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  character: string; // public/chars/<character>/
  scenes: Scene[];
  audio: {src: string; at: number; volume: number}[];
  sfx: {src: string; at: number; volume: number; len?: number}[];
};
