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
  visual: string; // Illustrations のキー
  caption?: string; // 中央画像下端のラベル帯
  bottom?: CardSpec[]; // 下部カード（最大 3 段）
};

export type ShortStoryboard = {
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  reference: { source_id: string; rights_status: string; note: string };
  background: { rayCount: number; colorA: string; colorB: string; degPerSec: number };
  cuts: ShortCut[];
};
