import { CalculateMetadataFunction, staticFile } from "remotion";
import { getAudioDurationInSeconds } from "@remotion/media-utils";
import script from "./sample-72rule.json";

export const FPS = 30;
// ナレーション前後の間（フレーム）
const LEAD_IN = 6;
const TAIL = 10;
// 冒頭と最後の余白
const OPENING = 12;
const ENDING = 60;

export type Line = {
  scene: string;
  text: string;
  speech: string;
  voice: string | null;
  // 動画全体でのフレーム位置（ナレーション開始 / 行の終わり）
  from: number;
  voiceFrom: number;
  to: number;
};

export type SceneRange = {
  name: string;
  from: number;
  to: number;
  // シーン内での各行の開始フレーム（シーン先頭からの相対値）
  beats: number[];
};

export type SampleProps = {
  lines: Line[];
  scenes: SceneRange[];
};

export const SCRIPT = script;

const exists = async (path: string) => {
  try {
    const res = await fetch(staticFile(path), { method: "HEAD" });
    return res.ok;
  } catch {
    return false;
  }
};

// public/voice/<id>/NNN.wav の長さから各行のタイミングを決める
export const calculateSampleMetadata: CalculateMetadataFunction<
  SampleProps
> = async () => {
  let cursor = OPENING;
  const lines: Line[] = [];
  for (const [i, s] of script.slides.entries()) {
    const voicePath = `voice/${script.id}/${String(i).padStart(3, "0")}.wav`;
    const hasVoice = await exists(voicePath);
    const seconds = hasVoice
      ? await getAudioDurationInSeconds(staticFile(voicePath))
      : 1 + s.speech.length * 0.13;
    const from = cursor;
    const voiceFrom = from + LEAD_IN;
    const to = voiceFrom + Math.ceil(seconds * FPS) + TAIL;
    lines.push({ ...s, voice: hasVoice ? voicePath : null, from, voiceFrom, to });
    cursor = to;
  }

  const scenes: SceneRange[] = [];
  for (const line of lines) {
    const last = scenes[scenes.length - 1];
    if (last && last.name === line.scene) {
      last.to = line.to;
      last.beats.push(line.voiceFrom - last.from);
    } else {
      scenes.push({
        name: line.scene,
        from: scenes.length === 0 ? 0 : line.from,
        to: line.to,
        beats: [line.voiceFrom - (scenes.length === 0 ? 0 : line.from)],
      });
    }
  }
  scenes[scenes.length - 1].to += ENDING;

  return {
    durationInFrames: scenes[scenes.length - 1].to,
    props: { lines, scenes },
  };
};
