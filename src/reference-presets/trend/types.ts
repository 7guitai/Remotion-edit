import type { CardRole } from "../shorts2ch/types";

export type { CardRole };

export const TREND_COLORS: Record<CardRole, string> = {
  speakerA: "#D2143A", // 外国人・科学者（驚き・疑問）
  speakerB: "#1A55D8", // 日本人（マイペース）
  narrator: "#138A43", // 解説
  tsukkomi: "#C46A00", // ツッコミ・視聴者の声
  sceneLabel: "#111111", // 見出し
};

export type TrendCard = {
  text: string; // 表示テキスト（話者名「台詞」形式）
  speech?: string; // 読み上げ文
  role: CardRole;
  delay_ms?: number;
  voice?: string;
  voice_ms?: number;
  fontScale?: number; // オチなど大きく見せたいとき（自動フィットの上限を上げる）
  enter?: "left" | "pop";
};

export type TrendCut = {
  id: string;
  duration_ms: number;
  beat: string;
  photo: { src: string; position?: string };
  top: TrendCard;
  bottom?: TrendCard[];
};

export type TrendStoryboard = {
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  reference: { source_id: string; rights_status: string; note: string };
  background: { rayCount: number; colorA: string; colorB: string; degPerSec: number };
  illustrations_dir: string;
  illustrations: Record<string, { title: string; url: string; page?: string; site: string }>;
  voices: Partial<Record<CardRole, { speaker: number; name: string; speed: number; pitch?: number; intonation?: number }>>;
  bgm?: { file: string; title: string; credit: string; page: string; url: string; volume: number };
  se?: { card: string; punch: string; volume: number };
  credits?: string[];
  cuts: TrendCut[];
};
