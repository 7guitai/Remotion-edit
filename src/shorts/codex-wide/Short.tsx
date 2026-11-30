import React from "react";
import { AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Eyecatches } from "../common/Eyecatch";
import { AppIcon } from "../common/parts";
import { Subtitle } from "../common/Subtitle";
import envelope from "./envelope.json";
import { SCENES } from "./scenes";
import { ASSET, C, CHAPTERS, FONT, SCRIPT, TIMELINE, TIMING } from "./theme";

// ================= 横動画（1920×1080）の掛け合い解説 =================
// 上：ヘッダー（タイトル＋章）／中央：ステージ／下：テロップ／左右：キャラクター

// ---------------- 背景：白ベースに、薄い緑のぼかし＋細い方眼 ----------------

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
        opacity: 0.22,
      }}
    />
  );
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ice} 0%, ${C.bg} 100%)`, overflow: "hidden" }}>
      {blob(300, 300, 380, 80, 0)}
      {blob(1600, 700, 420, 95, 2)}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(rgba(46,156,98,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(46,156,98,0.06) 1px, transparent 1px)",
          backgroundSize: "48px 48px",
        }}
      />
    </AbsoluteFill>
  );
};

// ---------------- ヘッダー：左にタイトル、右に章の一覧（今の章をハイライト） ----------------

const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 18 } });
  const cur = [...TIMELINE.scenes].reverse().find((sc) => sc.from <= frame) ?? TIMELINE.scenes[0];
  const curIdx = CHAPTERS.indexOf(cur.chapter);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: 1920,
        height: 100,
        display: "flex",
        alignItems: "center",
        gap: 18,
        padding: "0 36px",
        background: "rgba(255,255,255,0.9)",
        boxShadow: "0 4px 18px rgba(31,58,47,0.08)",
        borderBottom: `4px solid ${C.green}`,
        opacity: s,
        transform: `translateY(${(1 - s) * -30}px)`,
      }}
    >
      <AppIcon icon="openai" color="#000" size={60} />
      <div style={{ marginRight: 30 }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 20, color: C.green }}>{SCRIPT.header.kicker}</div>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 40, color: C.ink, lineHeight: 1.1, whiteSpace: "nowrap" }}>{SCRIPT.header.title}</div>
      </div>
      <div style={{ flex: 1, display: "flex", gap: 6, justifyContent: "flex-end" }}>
        {CHAPTERS.map((ch, i) => (
          <div
            key={ch}
            style={{
              fontFamily: FONT,
              fontWeight: 900,
              fontSize: 19,
              padding: "7px 12px 9px",
              borderRadius: 10,
              whiteSpace: "nowrap",
              background: i === curIdx ? C.deep : i < curIdx ? C.pale : "rgba(31,58,47,0.05)",
              color: i === curIdx ? C.light : i < curIdx ? C.green : C.gray,
            }}
          >
            {ch}
          </div>
        ))}
      </div>
    </div>
  );
};

// テロップの話者名
const NameTag = (name: string, color: string) => (
  <div style={{ display: "flex", alignItems: "center", gap: 10, background: C.white, borderRadius: 12, padding: "4px 18px 7px 12px", boxShadow: "0 4px 12px rgba(0,0,0,0.2)", border: `3px solid ${color}` }}>
    <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 26, color: C.ink }}>{name}</div>
  </div>
);

// 左右のキャラクター（横動画用の位置と大きさ）
const LAYOUT = {
  metan: { x: 140, feetY: 1150, scale: 0.4, flip: false },
  zundamon: { x: 1785, feetY: 1150, scale: 0.44, flip: true },
};

export const CodexWide: React.FC = () => (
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
    {/* 章の切れ目のアイキャッチ（この間は BGM も消す） */}
    <Eyecatches
      breaks={TIMELINE.breaks}
      chapters={CHAPTERS}
      width={1920}
      height={1080}
      colors={{ bg: C.ice, ink: C.ink, accent: C.green, soft: C.pale, sub: C.sub }}
      logo={<AppIcon icon="openai" color="#000" size={88} />}
      label="Codex 完全ガイド"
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
