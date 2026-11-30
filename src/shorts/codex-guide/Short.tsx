import React from "react";
import { AbsoluteFill, interpolate, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Eyecatches } from "../common/Eyecatch";
import { AppIcon } from "../common/parts";
import { Subtitle } from "../common/Subtitle";
import envelope from "./envelope.json";
import { SCENES } from "./scenes";
import { ASSET, C, CHAPTERS, FONT, GRAD, SCRIPT, TIMELINE, TIMING } from "./theme";

// ================= 横動画（1920×1080）本番：Codex の使い方 完全版 =================

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const blob = (x: number, y: number, r: number, speed: number, phase: number) => (
    <div
      style={{
        position: "absolute",
        left: x + Math.sin(frame / speed + phase) * 140 - r,
        top: y + Math.cos(frame / (speed * 1.3) + phase) * 80 - r,
        width: r * 2,
        height: r * 2,
        borderRadius: r,
        background: C.mint,
        filter: "blur(110px)",
        opacity: 0.2,
      }}
    />
  );
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ice} 0%, ${C.bg} 100%)`, overflow: "hidden" }}>
      {blob(300, 300, 380, 80, 0)}
      {blob(1600, 700, 420, 95, 2)}
      <AbsoluteFill
        style={{
          backgroundImage: "linear-gradient(rgba(46,156,98,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(46,156,98,0.06) 1px, transparent 1px)",
          backgroundSize: "48px 48px",
        }}
      />
    </AbsoluteFill>
  );
};

// ヘッダー：章が多いので、今の章名＋全体の進み具合（細いバー）
const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 18 } });
  const cur = [...TIMELINE.scenes].reverse().find((sc) => sc.from <= frame) ?? TIMELINE.scenes[0];
  const curIdx = CHAPTERS.indexOf(cur.chapter);
  const progress = frame / (durationInFrames - 1);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: 1920,
        height: 100,
        background: "rgba(255,255,255,0.92)",
        boxShadow: "0 4px 18px rgba(31,58,47,0.08)",
        opacity: s,
        transform: `translateY(${(1 - s) * -30}px)`,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "0 36px", height: 94 }}>
        <AppIcon icon="openai" color="#000" size={60} />
        <div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 20, color: C.green }}>{SCRIPT.header.kicker}</div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 40, color: C.ink, lineHeight: 1.1, whiteSpace: "nowrap" }}>{SCRIPT.header.title}</div>
        </div>
        <div style={{ flex: 1 }} />
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 22, color: C.sub }}>
            CHAPTER {String(curIdx + 1).padStart(2, "0")} / {String(CHAPTERS.length).padStart(2, "0")}
          </div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 30, color: C.light, background: C.deep, borderRadius: 12, padding: "6px 22px 9px", whiteSpace: "nowrap" }}>
            {cur.chapter}
          </div>
        </div>
      </div>
      <div style={{ height: 6, background: "rgba(31,58,47,0.08)" }}>
        <div style={{ width: `${progress * 100}%`, height: "100%", background: GRAD }} />
      </div>
    </div>
  );
};

const NameTag = (name: string, color: string) => (
  <div style={{ display: "flex", alignItems: "center", gap: 10, background: C.white, borderRadius: 12, padding: "4px 18px 7px 12px", boxShadow: "0 4px 12px rgba(0,0,0,0.2)", border: `3px solid ${color}` }}>
    <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 26, color: C.ink }}>{name}</div>
  </div>
);

const LAYOUT = {
  metan: { x: 140, feetY: 1150, scale: 0.4, flip: false },
  zundamon: { x: 1785, feetY: 1150, scale: 0.44, flip: true },
};

// 出典（右下に小さく）
const Credit: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 30], [0, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", right: 24, bottom: 10, fontFamily: FONT, fontWeight: 700, fontSize: 16, color: "rgba(31,58,47,0.45)", opacity: o, zIndex: 6 }}>
      {SCRIPT.header.badge}
    </div>
  );
};

export const CodexGuide: React.FC = () => (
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
    <Subtitle
      lines={TIMELINE.lines}
      top={840}
      left={330}
      width={1260}
      maxFontSize={56}
      background="rgba(31,58,47,0.95)"
      highlight={C.light}
      renderName={NameTag}
      boxStyle={{ minHeight: 170, padding: "38px 36px 30px" }}
    />
    <Character id="metan" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.metan} />
    <Character id="zundamon" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.zundamon} />
    <Credit />
    <Eyecatches
      breaks={TIMELINE.breaks}
      chapters={CHAPTERS}
      width={1920}
      height={1080}
      colors={{ bg: C.ice, ink: C.ink, accent: C.green, soft: C.pale, sub: C.sub }}
      logo={<AppIcon icon="openai" color="#000" size={88} />}
      label="Codex の使い方 完全版"
    />
    <ShortAudio
      mutes={TIMELINE.breaks}
      lines={TIMELINE.lines}
      total={TIMELINE.total}
      voice={(i) => ASSET(`voice/${String(i).padStart(3, "0")}.wav`)}
      bgmFile={SCRIPT.bgm.file}
      hasVoice={(i) => TIMING[i] !== undefined}
    />
  </AbsoluteFill>
);
