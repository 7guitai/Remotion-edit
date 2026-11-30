import React from "react";
import { AbsoluteFill, Sequence, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Eyecatches } from "../common/Eyecatch";
import { Subtitle } from "../common/Subtitle";
import envelope from "./envelope.json";
import { SCENES } from "./scenes";
import { ASSET, C, CHAPTERS, FONT, SCRIPT, TIMELINE, TIMING } from "./theme";

// ================= 横動画（1920×1080）のひな形 =================

// ---------------- 背景（明るいグラデーション。公式画面をぼかして敷くなど動画ごとに変える） ----------------

const Background: React.FC = () => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ice} 0%, ${C.bg} 60%, ${C.bg} 100%)` }} />
);

// ---------------- ヘッダー（横動画）：左にタイトル、右に章の一覧 ----------------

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
        borderBottom: `4px solid ${C.accent}`,
        opacity: s,
        transform: `translateY(${(1 - s) * -30}px)`,
      }}
    >
      <div style={{ marginRight: 30 }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 20, color: C.accent }}>{SCRIPT.header.kicker}</div>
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
              background: i === curIdx ? C.deep : "rgba(31,58,47,0.05)",
              color: i === curIdx ? C.accent2 : C.gray,
            }}
          >
            {ch}
          </div>
        ))}
      </div>
    </div>
  );
};

// 左右のキャラクター（横動画用の位置と大きさ）
const LAYOUT = {
  metan: { x: 140, feetY: 1150, scale: 0.4, flip: false },
  zundamon: { x: 1785, feetY: 1150, scale: 0.44, flip: true },
};

// ---------------- 全体 ----------------

export const __Component__: React.FC = () => (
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
    {/* テロップの { } で囲んだ部分は highlight の色になる */}
    <Subtitle lines={TIMELINE.lines} top={840} left={330} width={1260} maxFontSize={56} background={C.deep} highlight={C.accent2} boxStyle={{ minHeight: 170, padding: "38px 36px 30px" }} />
    <Character id="metan" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.metan} />
    <Character id="zundamon" lines={TIMELINE.lines} envelope={envelope as number[][]} layout={LAYOUT.zundamon} />
    {/* 章の切れ目のアイキャッチ（この間は BGM も消す） */}
    <Eyecatches
      breaks={TIMELINE.breaks}
      chapters={CHAPTERS}
      width={1920}
      height={1080}
      colors={{ bg: C.ice, ink: C.ink, accent: C.accent, soft: "#e7f6ec", sub: C.sub }}
      label={SCRIPT.header.title}
    />
    {/* セリフ音声＋BGM（BGM は小さめ＋セリフ中はさらに下げる。音声が無いセリフは鳴らさない） */}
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
