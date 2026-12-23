import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  Sequence,
  Series,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Episode } from "../../episodes";
import { ResolvedSlide } from "../../slides";
import { Visual } from "../paper/PaperSlide";
import { PAPER, sans, serif } from "../paper/theme";
import { SE_VOLUME } from "../../theme";

// 横型（1920×1080）の掛け合い解説。
// 上: シリーズ名と章タイトル / 中央: 図解（keep のスライドは直前の図解を出したまま）
// 下: 話者の名前つき字幕 / 左右下: 立ち絵（話している方が前に出る）

const W = 1920;
const H = 1080;
const PANEL = { top: 120, left: 420, width: 1080, height: 640 };
const CAPTION = { top: 790, left: 420, width: 1080 };

type Group = { start: number; duration: number; head: ResolvedSlide };

// keep のスライドを直前の図解にまとめる
const groupSlides = (slides: ResolvedSlide[]): Group[] => {
  const groups: Group[] = [];
  let t = 0;
  for (const s of slides) {
    if (s.slide.keep && groups.length) {
      groups[groups.length - 1].duration += s.durationInFrames;
    } else {
      groups.push({ start: t, duration: s.durationInFrames, head: s });
    }
    t += s.durationInFrames;
  }
  return groups;
};

// 章タイトル（chapter を付けたスライドから次の chapter まで）
const chapterAt = (slides: ResolvedSlide[], index: number) => {
  for (let i = index; i >= 0; i--) {
    if (slides[i].slide.chapter) return slides[i].slide.chapter as string;
  }
  return "";
};

export const TalkVideo: React.FC<{ episode: Episode; slides: ResolvedSlide[] }> = ({ episode, slides }) => {
  const groups = groupSlides(slides);
  return (
    <AbsoluteFill style={{ background: PAPER.paper, fontFamily: sans, color: PAPER.ink }}>
      {/* 図解 */}
      <Series>
        {groups.map((g, i) => (
          <Series.Sequence key={i} durationInFrames={g.duration}>
            <Panel resolved={g.head} />
          </Series.Sequence>
        ))}
      </Series>
      {/* 字幕・立ち絵・音声（1行ずつ） */}
      <Series>
        {slides.map((s, i) => (
          <Series.Sequence key={i} durationInFrames={s.durationInFrames}>
            <Header episode={episode} chapter={chapterAt(slides, i)} />
            <Sprites episode={episode} resolved={s} />
            <Caption episode={episode} resolved={s} />
            {s.voice ? (
              <Sequence from={s.voiceStart}>
                <Audio src={staticFile(s.voice)} />
              </Sequence>
            ) : null}
            {s.slide.se && episode.sounds?.[s.slide.se] ? (
              <Audio src={staticFile(episode.sounds[s.slide.se].file)} volume={SE_VOLUME} />
            ) : null}
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};

const Header: React.FC<{ episode: Episode; chapter: string }> = ({ episode, chapter }) => (
  <div style={{ position: "absolute", top: 40, left: 64, right: 64 }}>
    <div style={{ display: "flex", alignItems: "baseline", gap: 28 }}>
      <div style={{ fontWeight: 700, fontSize: 26, color: PAPER.accent }}>{episode.look?.label ?? episode.series}</div>
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 40, color: PAPER.ink }}>{chapter}</div>
    </div>
    <div style={{ height: 2, background: PAPER.ink, marginTop: 14 }} />
  </div>
);

const Panel: React.FC<{ resolved: ResolvedSlide }> = ({ resolved }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 200 }, durationInFrames: 12 });
  const { slide } = resolved;
  const isIllust = slide.type === undefined || slide.type === "illust";
  return (
    <div
      style={{
        position: "absolute",
        ...PANEL,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: isIllust ? "center" : "stretch",
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
      }}
    >
      {isIllust ? <Illust resolved={resolved} /> : <div style={{ zoom: 0.9 }}><Visual resolved={resolved} /></div>}
      {slide.cite ? (
        <div style={{ position: "absolute", bottom: -6, right: 0, fontWeight: 500, fontSize: 24, color: PAPER.muted }}>
          出典：{slide.cite}
        </div>
      ) : null}
    </div>
  );
};

// テロップ＋イラスト（イラストが無いときはテロップだけ大きく）
const Illust: React.FC<{ resolved: ResolvedSlide }> = ({ resolved }) => {
  const { slide } = resolved;
  const image = "image" in slide ? (slide.image as string) : null;
  const lines = slide.text.split("\n");
  const big = !resolved.hasImage;
  return (
    <>
      <div
        style={{
          fontFamily: serif,
          fontWeight: 700,
          fontSize: big ? 80 : 64,
          lineHeight: 1.35,
          textAlign: "center",
          marginBottom: big ? 0 : 28,
        }}
      >
        {lines.map((l, i) => (
          <div key={i}>
            <Marked text={l} />
          </div>
        ))}
      </div>
      {resolved.hasImage && image ? (
        <Img src={staticFile(`illustrations/${image}`)} style={{ maxHeight: 380, maxWidth: 700, objectFit: "contain" }} />
      ) : null}
    </>
  );
};

const Marked: React.FC<{ text: string }> = ({ text }) => (
  <>
    {text.split(/(【[^】]+】)/).map((part, i) =>
      part.startsWith("【") ? (
        <span key={i} style={{ color: PAPER.accent }}>
          {part.slice(1, -1)}
        </span>
      ) : (
        <React.Fragment key={i}>{part}</React.Fragment>
      ),
    )}
  </>
);

const currentChunk = (resolved: ResolvedSlide, t: number) => {
  const chunks = resolved.captions ?? [
    { text: (resolved.slide.speech ?? resolved.slide.text).replace(/\n/g, ""), start: 0, end: 999 },
  ];
  const index = Math.max(
    0,
    chunks.findIndex((c, i) => t < c.end || i === chunks.length - 1),
  );
  return { chunk: chunks[index], index };
};

const Caption: React.FC<{ episode: Episode; resolved: ResolvedSlide }> = ({ episode, resolved }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame - resolved.voiceStart) / fps;
  const { chunk, index } = currentChunk(resolved, t);
  const since = (t - (index === 0 ? -1 : chunk.start)) * fps;
  const fade = interpolate(since, [0, 3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sp = episode.speakers?.[resolved.slide.speaker ?? ""];
  const width = [...chunk.text].reduce((w, ch) => w + (/[\x20-\x7e]/.test(ch) ? 0.55 : 1), 0);
  const size = [60, 54, 48, 44].find((s) => Math.ceil((width * s) / CAPTION.width) <= 2) ?? 44;
  return (
    <div style={{ position: "absolute", top: CAPTION.top, left: CAPTION.left, width: CAPTION.width }}>
      <div style={{ height: 1, background: PAPER.rule }} />
      {sp ? (
        <div style={{ marginTop: 16, fontWeight: 700, fontSize: 28, color: sp.color }}>{sp.name}</div>
      ) : null}
      <div
        style={{
          marginTop: 6,
          fontWeight: 700,
          fontSize: size,
          lineHeight: 1.4,
          opacity: fade,
          lineBreak: "strict",
        }}
      >
        {chunk.text}
      </div>
    </div>
  );
};

const isSpeaking = (resolved: ResolvedSlide, t: number) => {
  if (!resolved.voice) return false;
  const chunks = resolved.captions;
  if (!chunks) return t >= 0;
  return chunks.some((c) => t >= c.start && t < c.end - 0.08);
};

const Sprites: React.FC<{ episode: Episode; resolved: ResolvedSlide }> = ({ episode, resolved }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame - resolved.voiceStart) / fps;
  const speakers = episode.speakers ?? {};
  return (
    <>
      {Object.entries(speakers).map(([key, sp]) => {
        const active = resolved.slide.speaker === key;
        const expr = active ? (resolved.slide.expression ?? "normal") : "normal";
        const img = sp.images[expr] ?? sp.images.normal;
        if (!img) return null;
        const talking = active && img.talk && isSpeaking(resolved, t) && Math.floor(frame / 4) % 2 === 0;
        const pop = active ? spring({ frame, fps, config: { damping: 14, stiffness: 170 }, durationInFrames: 14 }) : 1;
        const height = sp.height ?? 760;
        return (
          <Img
            key={key}
            src={staticFile(talking && img.talk ? img.talk : img.file)}
            style={{
              position: "absolute",
              top: H - height * 0.82 + (active ? 0 : 18),
              [sp.side]: sp.side === "left" ? -70 : -30,
              height,
              opacity: active ? 1 : 0.78,
              transform: `translateY(${interpolate(pop, [0, 1], [14, 0])}px)`,
              filter: active ? undefined : "saturate(0.7)",
            }}
          />
        );
      })}
    </>
  );
};

export const TALK_SIZE = { W, H };
