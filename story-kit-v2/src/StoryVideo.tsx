import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, Series, staticFile, useVideoConfig } from "remotion";
import { StoryPage } from "./StoryPage";
import { HEAD_ONE, HEAD_PILL, HEAD_S, HEAD_TWO, SukattoPage, SukattoTitle, SukattoTitle1, SukattoTitle2, SukattoTitlePill } from "./SukattoPage";
import { getEpisode } from "./episodes";
import { isV2, leadIn } from "./timing";
import type { StoryProps } from "./timing";

// カットを順に並べ、各カットの頭（LEAD_IN 後）で読み上げ、BGM は全体に流して最初と最後だけフェード。
// muteBgm=true（--props='{"muteBgm":true}'）で BGM なし版（アプリで曲を付ける用）
export const StoryVideo: React.FC<StoryProps> = ({ episodeId, cuts, muteBgm }) => {
  const ep = getEpisode(episodeId);
  const { durationInFrames, fps } = useVideoConfig();
  const level = muteBgm ? 0 : (ep.bgmVolume ?? 0.22);
  const title: [string, string] = [ep.storyTitle?.[0] ?? "心にしみる話", ep.storyTitle?.[1] ?? ep.title];
  const v2 = isV2(ep);
  const sukatto = ep.style === "sukatto" || v2;
  const LEAD_IN = leadIn(ep);
  // v2：BGM は 0 フレーム目から通常の音量（フェードインなし）、最後もフェードアウトしない（ループ用）。
  // bgm2At のカットの頭で bgm2 に切り替える（4 フレームで入れ替え）
  const starts = cuts.reduce<number[]>((a, c) => [...a, a[a.length - 1] + c.durationInFrames], [0]);
  const sw = v2 && ep.bgm2 && ep.bgm2At !== undefined ? starts[Math.min(ep.bgm2At, cuts.length)] : durationInFrames;
  const level2 = muteBgm ? 0 : (ep.bgm2Volume ?? level);
  // 3 曲目（bgm3At のカットから）。bgm2 は 3 曲目の頭までで止める
  const sw3 = v2 && ep.bgm3 && ep.bgm3At !== undefined ? starts[Math.min(ep.bgm3At, cuts.length)] : durationInFrames;
  const level3 = muteBgm ? 0 : (ep.bgm3Volume ?? level);
  // bgmMute のカットは BGM を止める（3 フレームで下げ、次のカットで戻す）。f は全体のフレーム
  const muted = cuts.map((c, i) => (c.slide.bgmMute ? [starts[i], starts[i + 1]] : null)).filter((x): x is number[] => !!x);
  const duck = (f: number) => muted.reduce((k, [a, b]) => Math.min(k, interpolate(f, [a - 3, a, b, b + 3], [1, 0, 0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })), 1);
  const head = ep.head === "pill" ? HEAD_PILL : ep.head === "two" ? HEAD_TWO : ep.head === "one" ? HEAD_ONE : HEAD_S;
  return (
    <AbsoluteFill style={{ background: "#120b08" }}>
      <Series>
        {cuts.map((c, i) => (
          <Series.Sequence key={i} durationInFrames={c.durationInFrames}>
            {sukatto ? (
              <SukattoPage slide={c.slide} v2={v2} index={i} head={head} capMode={ep.capStyle} charStyle={ep.charStyle} cam={ep.camera} />
            ) : (
              <StoryPage slide={c.slide} title={title} />
            )}
            {(c.slide.se ? (Array.isArray(c.slide.se) ? c.slide.se : [c.slide.se]) : []).map((se, k) => (
              <Sequence key={`se${k}`} from={Math.round((se.at ?? 0) * fps)}>
                <Audio src={staticFile(`se/${se.file}`)} volume={se.volume ?? 0.6} />
              </Sequence>
            ))}
            {c.voice ? (
              <Sequence from={LEAD_IN}>
                <Audio src={staticFile(c.voice)} />
              </Sequence>
            ) : null}
          </Series.Sequence>
        ))}
      </Series>
      {sukatto ? (
        ep.head === "pill" ? (
          <SukattoTitlePill series={title[0]} text={title[1]} accent={ep.headAccent ?? ep.storyTitle?.[2]} glow={ep.headGlow} />
        ) : ep.head === "one" ? (
          <SukattoTitle1 text={title[1]} label={ep.seriesLabel} />
        ) : ep.head === "two" ? (
          <SukattoTitle2 series={title[0]} text={title[1]} />
        ) : (
          <SukattoTitle text={title[1]} />
        )
      ) : null}
      {v2 && ep.bgm && level > 0 ? (
        <Sequence durationInFrames={sw}>
          <Audio
            src={staticFile(`bgm/${ep.bgm.file}`)}
            loop
            volume={(f) => interpolate(f, [sw - 4, sw], [level, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * duck(f)}
          />
        </Sequence>
      ) : null}
      {v2 && ep.bgm2 && level2 > 0 && sw < durationInFrames ? (
        <Sequence from={sw} durationInFrames={Math.max(1, sw3 - sw)}>
          <Audio src={staticFile(`bgm/${ep.bgm2.file}`)} loop volume={(f) => level2 * duck(f + sw)} />
        </Sequence>
      ) : null}
      {v2 && ep.bgm3 && level3 > 0 && sw3 < durationInFrames ? (
        <Sequence from={sw3}>
          <Audio src={staticFile(`bgm/${ep.bgm3.file}`)} loop volume={(f) => level3 * duck(f + sw3)} />
        </Sequence>
      ) : null}
      {!v2 && ep.bgm && level > 0 ? (
        <Audio
          src={staticFile(`bgm/${ep.bgm.file}`)}
          loop
          loopVolumeCurveBehavior="extend"
          volume={(f) =>
            interpolate(f, [0, 15, durationInFrames - 45, durationInFrames], [0, level, level, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
