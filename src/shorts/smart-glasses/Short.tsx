import React from "react";
import { AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Eyecatches } from "../common/Eyecatch";
import { Subtitle } from "../common/Subtitle";
import envelope from "./envelope.json";
import { Glasses, SCENES } from "./scenes";
import { ASSET, C, CHAPTERS, FONT, GRAD, SCRIPT, TIMELINE, TIMING } from "./theme";

// ================= 横動画（1920×1080）：AIスマートグラス 徹底比較 =================

// 背景：白ベース＋やわらかな同心円（レンズのイメージ）
const Background: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ice} 0%, ${C.bg} 100%)`, overflow: "hidden" }}>
      {[0, 1].map((k) => (
        <div
          key={k}
          style={{
            position: "absolute",
            left: (k ? 1500 : 80) - 450 + Math.sin(frame / 120 + k) * 30,
            top: (k ? 700 : 250) - 450,
            width: 900,
            height: 900,
            borderRadius: 450,
            background: `repeating-radial-gradient(circle, rgba(46,156,98,0.06) 0 2px, transparent 2px 46px)`,
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 18 } });
  const cur = [...TIMELINE.scenes].reverse().find((sc) => sc.from <= frame) ?? TIMELINE.scenes[0];
  const curIdx = CHAPTERS.indexOf(cur.chapter);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 100, background: "rgba(255,255,255,0.94)", boxShadow: "0 4px 18px rgba(31,59,50,0.08)", opacity: s, transform: `translateY(${(1 - s) * -30}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16, padding: "0 32px", height: 94 }}>
        <div style={{ width: 120, height: 60, borderRadius: 16, background: C.pale, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Glasses width={104} camera />
        </div>
        <div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 20, color: C.green }}>{SCRIPT.header.kicker}</div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 40, color: C.ink, lineHeight: 1.1, whiteSpace: "nowrap" }}>{SCRIPT.header.title}</div>
        </div>
        <div style={{ flex: 1 }} />
        <div style={{ display: "flex", gap: 6 }}>
          {CHAPTERS.map((ch, i) => (
            <div
              key={ch}
              style={{
                fontFamily: FONT,
                fontWeight: 900,
                fontSize: 20,
                padding: "7px 14px 9px",
                borderRadius: 10,
                whiteSpace: "nowrap",
                background: i === curIdx ? C.deep : i < curIdx ? C.pale : "rgba(31,59,50,0.05)",
                color: i === curIdx ? C.light : i < curIdx ? C.green : C.gray,
              }}
            >
              {ch}
            </div>
          ))}
        </div>
      </div>
      <div style={{ height: 6, background: "rgba(31,59,50,0.08)" }}>
        <div style={{ width: `${(frame / (durationInFrames - 1)) * 100}%`, height: "100%", background: GRAD }} />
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

export const SmartGlasses: React.FC = () => (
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
    <Subtitle lines={TIMELINE.lines} top={840} left={330} width={1260} maxFontSize={56} background="rgba(31,59,50,0.95)" highlight={C.light} renderName={NameTag} boxStyle={{ minHeight: 170, padding: "38px 36px 30px" }} />
    <Character id="metan" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.metan} />
    <Character id="zundamon" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.zundamon} />
    <div style={{ position: "absolute", right: 24, bottom: 10, fontFamily: FONT, fontWeight: 700, fontSize: 16, color: "rgba(31,59,50,0.45)", zIndex: 6 }}>{SCRIPT.header.badge}</div>
    <Eyecatches
      breaks={TIMELINE.breaks}
      chapters={CHAPTERS}
      width={1920}
      height={1080}
      colors={{ bg: C.ice, ink: C.ink, accent: C.green, soft: C.pale, sub: C.sub }}
      logo={<Glasses width={220} camera />}
      label="AIスマートグラス 徹底比較"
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
