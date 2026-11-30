import React from "react";
import { AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Subtitle } from "../common/Subtitle";
import envelope from "./envelope.json";
import { SCENES, Sparkle } from "./scenes";
import { ASSET, C, CHAPTERS, FONT, GRAD, SCRIPT, TIMELINE, TIMING } from "./theme";

// 背景：白ベース＋小さなきらめきがゆっくり漂う
const Background: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ice} 0%, ${C.bg} 100%)`, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 300, top: 600, width: 900, height: 900, borderRadius: 450, background: C.mint, filter: "blur(130px)", opacity: 0.18 }} />
      {[
        [120, 420, 40],
        [960, 520, 30],
        [80, 1000, 28],
        [990, 1050, 44],
      ].map(([x, y, s], i) => (
        <div key={i} style={{ position: "absolute", left: x, top: y + Math.sin((frame + i * 30) / 30) * 12, opacity: 0.35 }}>
          <Sparkle size={s} rotate={frame * 0.5 + i * 20} />
        </div>
      ))}
    </AbsoluteFill>
  );
};

const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 18 } });
  const cur = [...TIMELINE.scenes].reverse().find((sc) => sc.from <= frame) ?? TIMELINE.scenes[0];
  const curIdx = CHAPTERS.indexOf(cur.chapter);
  return (
    <div style={{ position: "absolute", top: 112, left: 0, width: 1080, background: "rgba(255,255,255,0.92)", boxShadow: "0 6px 24px rgba(31,58,47,0.08)", opacity: s, transform: `translateY(${(1 - s) * -40}px)` }}>
      <div style={{ padding: "18px 40px 16px", display: "flex", alignItems: "center", gap: 20 }}>
        <Sparkle size={76} />
        <div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 28, color: C.green }}>{SCRIPT.header.kicker}</div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 62, color: C.ink, lineHeight: 1.15, whiteSpace: "nowrap" }}>{SCRIPT.header.title}</div>
        </div>
      </div>
      <div style={{ display: "flex", gap: 6, padding: "0 40px 16px" }}>
        {CHAPTERS.map((ch, i) => (
          <div key={ch} style={{ flex: 1, height: 8, borderRadius: 4, background: i < curIdx ? C.mint : i === curIdx ? "transparent" : "rgba(31,58,47,0.08)", backgroundImage: i === curIdx ? GRAD : undefined }} />
        ))}
      </div>
    </div>
  );
};

export const GeminiTasksShort: React.FC = () => (
  <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
    <Background />
    {TIMELINE.scenes.map((scene, i) => {
      const Scene = SCENES[scene.type];
      return (
        <Sequence key={i} from={scene.from} durationInFrames={scene.end - scene.from} layout="none">
          <Scene scene={scene} />
        </Sequence>
      );
    })}
    <Header />
    <Subtitle lines={TIMELINE.lines} top={1108} background="rgba(31,58,47,0.95)" highlight={C.light} />
    <Character id="metan" lines={TIMELINE.lines} envelope={envelope as number[][]} />
    <Character id="zundamon" lines={TIMELINE.lines} envelope={envelope as number[][]} />
    <ShortAudio
      lines={TIMELINE.lines}
      total={TIMELINE.total}
      voice={(i) => ASSET(`voice/${String(i).padStart(3, "0")}.wav`)}
      bgmFile={SCRIPT.bgm.file}
      hasVoice={(i) => TIMING[i] !== undefined}
    />
  </AbsoluteFill>
);
