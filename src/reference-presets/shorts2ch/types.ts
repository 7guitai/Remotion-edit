// 2ch 風解説ショート（参考: ye7ufNgKvhE の抽象分析）の絵コンテ型。時間はすべて ms。
export type CardRole = "speakerA" | "speakerB" | "narrator" | "tsukkomi" | "sceneLabel";

export const ROLE_COLORS: Record<CardRole, string> = {
  speakerA: "#C81E1E", // 驚き・警告・メタ疑問
  speakerB: "#0B57D0", // マイペースな返答・天丼・締め
  narrator: "#0F7B3F", // 客観的な事実解説
  tsukkomi: "#B45309", // ツッコミ・視聴者代弁
  sceneLabel: "#111111", // 舞台・見出し
};

export type CardSpec = {
  text: string;
  speech?: string; // 読み上げ文（省略時は text）
  voice?: string; // public/ からの音声パス（make_short_audio.py が付与）
  voice_ms?: number;
  role: CardRole;
  delay_ms?: number; // カット開始からの表示開始
  enter?: "left" | "none";
  fontScale?: number;
};

export type ShortCut = {
  id: string;
  duration_ms: number;
  beat: string; // 物語上の役割（制作メモ）
  top: CardSpec;
  visual: string | VisualSpec; // 文字列なら自作 SVG（Illustrations のキー）
  caption?: string; // 中央画像下端のラベル帯
  bottom?: CardSpec[]; // 下部カード（最大 3 段）
};

// 中央枠の中身: 背景（色 or 画像）と、画像・文字のレイヤー。座標は枠に対する比率（x,y は中心）
export type SyncKey = "top" | `bottom-${number}`;
export type VisualItem = {
  src?: string; // illustrations_dir からの画像ファイル名
  text?: string;
  color?: string;
  x: number;
  y: number;
  h: number; // 枠の高さに対する比率（text は文字の高さ）
  anim?: "pop" | "slide" | "none";
  bob?: boolean;
  flip?: boolean;
  show?: SyncKey; // そのカードの表示と同時に出す
  hide?: SyncKey;
};
export type VisualSpec = { bg: string; bgImage?: string; items: VisualItem[] };

export type AssetInfo = { title: string; url: string; page?: string };

export type ShortStoryboard = {
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  reference: { source_id: string; rights_status: string; note: string };
  background: { rayCount: number; colorA: string; colorB: string; degPerSec: number };
  illustrations_dir?: string; // public/ からのディレクトリ
  illustrations?: Record<string, AssetInfo>;
  voices?: Partial<Record<CardRole, { speaker: number; name: string; speed: number; pitch?: number; intonation?: number }>>;
  bgm?: { file: string; title: string; credit: string; page: string; url: string; volume: number };
  se?: { card: string; punch: string; volume: number };
  credits?: string[];
  cuts: ShortCut[];
};
