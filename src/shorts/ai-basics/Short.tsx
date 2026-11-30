import React from "react";
import { AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Eyecatches } from "../common/Eyecatch";
import { Subtitle } from "../common/Subtitle";
import envelope from "./envelope.json";
import { SCENES } from "./scenes";
import { ASSET, C, CHAPTERS, FONT, GRAD, SCRIPT, TIMELINE, TIMING } from "./theme";

// ================= 横動画（1920×1080）：生成AI 超入門 =================

// 「AI」のバッジ（チャンネルのロゴ代わり）
export const AiBadge: React.FC<{ size: number }> = ({ size }) => (
  <div style={{ width: size, height: size, borderRadius: size * 0.28, background: GRAD, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "inset 0 -4px 0 rgba(0,0,0,0.12)" }}>
    <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: size * 0.46, color: "#fff", letterSpacing: "-0.02em" }}>AI</div>
  </div>
);

// 背景：ノートの罫線＋左の赤い縦線（入門の「ノート」モチーフ）
const Background: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ice} 0%, ${C.bg} 100%)`, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          backgroundImage: "linear-gradient(rgba(46,156,98,0.10) 2px, transparent 2px)",
          backgroundSize: "100% 56px",
          backgroundPosition: "0 18px",
        }}
      />
      <div style={{ position: "absolute", left: 250, top: 0, width: 3, height: 1080, background: "rgba(229,72,77,0.18)" }} />
      <div
        style={{
          position: "absolute",
          left: 1450 + Math.sin(frame / 90) * 60,
          top: 120 + Math.cos(frame / 110) * 40,
          width: 700,
          height: 700,
          borderRadius: 350,
          background: C.mint,
          filter: "blur(120px)",
          opacity: 0.18,
        }}
      />
    </AbsoluteFill>
  );
};

// ヘッダー：左に「AI」バッジとタイトル、右に章（番号と名前）
const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 18 } });
  const cur = [...TIMELINE.scenes].reverse().find((sc) => sc.from <= frame) ?? TIMELINE.scenes[0];
  const curIdx = CHAPTERS.indexOf(cur.chapter);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 100, background: "rgba(255,255,255,0.94)", boxShadow: "0 4px 18px rgba(34,64,47,0.08)", opacity: s, transform: `translateY(${(1 - s) * -30}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "0 36px", height: 94 }}>
        <AiBadge size={62} />
        <div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 20, color: C.green }}>{SCRIPT.header.kicker}</div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 40, color: C.ink, lineHeight: 1.1, whiteSpace: "nowrap" }}>
            <span style={{ background: `linear-gradient(transparent 60%, ${C.lemon} 60%)` }}>{SCRIPT.header.title}</span>
          </div>
        </div>
        <div style={{ flex: 1 }} />
        {/* 章の進み具合：丸い点＋今の章名 */}
        <div style={{ display: "flex", alignItems: "center", gap: 8, marginRight: 12 }}>
          {CHAPTERS.map((ch, i) => (
            <div key={ch} style={{ width: i === curIdx ? 30 : 12, height: 12, borderRadius: 6, background: i <= curIdx ? C.green : "rgba(34,64,47,0.12)" }} />
          ))}
        </div>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 30, color: C.ink, background: C.pale, border: `3px solid ${C.green}`, borderRadius: 999, padding: "4px 24px 7px", whiteSpace: "nowrap" }}>
          {String(curIdx + 1).padStart(2, "0")}　{cur.chapter}
        </div>
      </div>
      <div style={{ height: 6, background: "rgba(34,64,47,0.08)" }}>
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

export const AiBasics: React.FC = () => (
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
      background="rgba(34,64,47,0.95)"
      highlight={C.lemon}
      renderName={NameTag}
      boxStyle={{ minHeight: 170, padding: "38px 36px 30px" }}
    />
    <Character id="metan" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.metan} />
    <Character id="zundamon" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.zundamon} />
    <Eyecatches
      breaks={TIMELINE.breaks}
      chapters={CHAPTERS}
      width={1920}
      height={1080}
      colors={{ bg: C.ice, ink: C.ink, accent: C.green, soft: C.pale, sub: C.sub }}
      logo={<AiBadge size={88} />}
      label="生成AI 超入門"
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
