// plan JSON（python3 -m scripts.video_reference plan の出力）の型。
// 分析 JSON は直接読まない（変換アダプタ plan.py を経由する）。

export type EasingName = "linear" | "ease-in" | "ease-out" | "ease-in-out";

export type MotionSpec =
  | { type: "static"; preset_id?: string }
  | {
      type: "zoom";
      from: number;
      to: number;
      easing?: EasingName | null;
      duration_ms?: number | null;
      preset_id?: string;
    }
  | {
      type: "pan";
      // 内容の移動量（画面幅/高さに対する比率）
      dx: number;
      dy: number;
      easing?: EasingName | null;
      duration_ms?: number | null;
      preset_id?: string;
    };

export type EnterType = "pop" | "slide-up" | "fade" | "none";

export type PlanCut = {
  id: string;
  start_ms: number;
  end_ms: number;
  from_frame: number;
  duration_frames: number;
  text: string;
  title?: string | null;
  mark?: string | null;
  palette: number;
  enter: EnterType;
  motion: MotionSpec;
  shake: boolean;
};

export type SubtitleStyle = {
  position: "lower" | "middle" | "upper";
  max_chars_per_line: number;
  outline: boolean;
};

export type ReferencePlan = {
  plan_version: string;
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  total_ms: number;
  total_frames: number;
  has_audio: boolean;
  subtitle_style: SubtitleStyle;
  source_analysis: Record<string, unknown>;
  cuts: PlanCut[];
};
