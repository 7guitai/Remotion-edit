// 縦型ショートの一覧。scripts/new_short.py で新しく作ると、ここに自動で1行追加される
import React from "react";
import { AiSubscriptionShort } from "./ai-subscription/Short";
import { TIMELINE as AI_SUBSCRIPTION_TIMELINE } from "./ai-subscription/timeline";
import { OrcaShort } from "./orca/Short";
import { TIMELINE as ORCA_TIMELINE } from "./orca/theme";
import { GeminiMacShort } from "./gemini-mac/Short";
import { TIMELINE as GEMINI_MAC_TIMELINE } from "./gemini-mac/theme";
import { CodexWide } from "./codex-wide/Short";
import { TIMELINE as CODEX_WIDE_TIMELINE } from "./codex-wide/theme";
import { CodexGuide } from "./codex-guide/Short";
import { TIMELINE as CODEX_GUIDE_TIMELINE } from "./codex-guide/theme";
import { AiBasics } from "./ai-basics/Short";
import { TIMELINE as AI_BASICS_TIMELINE } from "./ai-basics/theme";
import { SmartGlasses } from "./smart-glasses/Short";
import { TIMELINE as SMART_GLASSES_TIMELINE } from "./smart-glasses/theme";
import { GeminiTasksShort } from "./gemini-tasks/Short";
import { TIMELINE as GEMINI_TASKS_TIMELINE } from "./gemini-tasks/theme";
import { ChannelTrailer, TRAILER_TIMELINE } from "./channel-trailer/Trailer";
import { PROMPT_LEVELS_TIMELINE, PromptLevelsShort } from "./prompt-levels/Short";
// <new-short-imports>

// width / height を省略すると縦型（1080×1920）。横動画は width: 1920, height: 1080
export type ShortEntry = { id: string; component: React.FC; durationInFrames: number; width?: number; height?: number };

export const SHORTS: ShortEntry[] = [
  { id: "ai-subscription-short", component: AiSubscriptionShort, durationInFrames: AI_SUBSCRIPTION_TIMELINE.total },
  { id: "orca-short", component: OrcaShort, durationInFrames: ORCA_TIMELINE.total },
  { id: "gemini-mac-short", component: GeminiMacShort, durationInFrames: GEMINI_MAC_TIMELINE.total },
  // 横動画（1920×1080）
  { id: "codex-wide", component: CodexWide, durationInFrames: CODEX_WIDE_TIMELINE.total, width: 1920, height: 1080 },
  { id: "codex-guide", component: CodexGuide, durationInFrames: CODEX_GUIDE_TIMELINE.total, width: 1920, height: 1080 },
  { id: "ai-basics", component: AiBasics, durationInFrames: AI_BASICS_TIMELINE.total, width: 1920, height: 1080 },
  { id: "smart-glasses", component: SmartGlasses, durationInFrames: SMART_GLASSES_TIMELINE.total, width: 1920, height: 1080 },
  { id: "gemini-tasks-short", component: GeminiTasksShort, durationInFrames: GEMINI_TASKS_TIMELINE.total },
  // チャンネル紹介の予告編（横）
  { id: "channel-trailer", component: ChannelTrailer, durationInFrames: TRAILER_TIMELINE.total, width: 1920, height: 1080 },
  { id: "prompt-levels-short", component: PromptLevelsShort, durationInFrames: PROMPT_LEVELS_TIMELINE.total },
  // <new-short-entries>
];
