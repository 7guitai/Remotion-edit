import { CalculateMetadataFunction, staticFile } from "remotion";
import { getAudioDurationInSeconds } from "@remotion/media-utils";
import { Episode, getEpisode, StorySlide } from "./episodes";
import { FPS, LEAD_IN } from "./theme";

export type Cut = { slide: StorySlide; voice: string | null; durationInFrames: number };
export type StoryProps = { episodeId: string; cuts: Cut[]; muteBgm?: boolean };

const exists = async (path: string) => {
  try {
    return (await fetch(staticFile(path), { method: "HEAD" })).ok;
  } catch {
    return false;
  }
};

// sukatto 形式は間を詰める（頭 2 フレーム・読み上げ＋0.25 秒）。それ以外は今までどおり
// chokotto（v2）は頭 0 フレーム（0秒目から声）・読み上げ＋0.05 秒（wav の後ろの無音 0.05 秒と合わせて文の間 ≈0.1 秒）、
// 最後のカットは読み上げが終わったら即終わり（余白なし＝ループしやすい）
export const isV2 = (ep: Episode) => ep.style === "chokotto";
export const leadIn = (ep: Episode) => (isV2(ep) ? 0 : ep.style === "sukatto" ? 2 : LEAD_IN);
const tail = (ep: Episode, last: boolean) => (isV2(ep) ? (last ? 0 : 0.05) : ep.style === "sukatto" ? 0.25 : 0.8);

// カットの長さ＝LEAD_IN ＋ max(seconds, 読み上げ＋0.8秒)。読み上げは public/voice/<id>/NNN.wav（NNN はカットの番号）
export const calculateMetadata: CalculateMetadataFunction<StoryProps> = async ({ props }) => {
  const ep = getEpisode(props.episodeId);
  const cuts: Cut[] = await Promise.all(
    ep.slides.map(async (slide, i) => {
      const path = `voice/${ep.id}/${String(i).padStart(3, "0")}.wav`;
      // voiceSec（match_voices.py が書く）があればそれを使う：重い書き出し中に exists / 長さの取得が失敗すると
      // カットが 1.4 秒に縮み、映像と音がずれる（2026-12-19 emachan で発生）
      const known = (slide as { voiceSec?: number }).voiceSec;
      const has = known !== undefined ? known > 0 : await exists(path);
      const last = i === ep.slides.length - 1;
      const voiceSec = has ? (known ?? (await getAudioDurationInSeconds(staticFile(path)))) + tail(ep, last) : 0;
      // v2 は読み上げの長さで決める（seconds は声がないカットだけ）
      const sec = has ? (isV2(ep) ? voiceSec + (slide.hold ?? 0) : Math.max(slide.seconds, voiceSec)) : slide.seconds;
      const fps = ep.fps ?? FPS;
      const n = leadIn(ep) + (isV2(ep) && last ? Math.round(sec * fps) : Math.ceil(sec * fps));
      return { slide, voice: has ? path : null, durationInFrames: n };
    }),
  );
  return { durationInFrames: cuts.reduce((a, c) => a + c.durationInFrames, 0), props: { ...props, cuts } };
};
