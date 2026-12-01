import React from "react";
import { AbsoluteFill, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { Pill, useRise, useSpring } from "../common/parts";
import { Subtitle } from "../common/Subtitle";
import { FONT, SHADOW, text } from "../common/theme";
import { buildTimeline, Line, TimedScene } from "../common/timeline";
import envelope from "./envelope.json";
import script from "./script.json";
import timing from "./timing.json";

// ================= チャンネル紹介の予告編（横 1920×1080・約40秒） =================

const C = {
  bg: "#f6faf7",
  ink: "#1c2621",
  sub: "#5b6b63",
  line: "#e1ece5",
  white: "#ffffff",
  deep: "#1f3a2f",
  green: "#2e9c62",
  mint: "#8fd6a8",
  pale: "#e7f6ec",
  light: "#bdf2cf",
  lemon: "#fff1a8",
};
const GRAD = `linear-gradient(90deg, ${C.green}, #43b07c 55%, ${C.mint})`;
const ASSET = (p: string) => staticFile(`shorts/channel-trailer/${p}`);

type SceneSpec = { type: "hook" | "pillars" | "promise" | "schedule" | "start" | "cta"; chapter: string; lines: Line[] };
const SCRIPT = script as unknown as { channelName: string; bgm: { file: string }; scenes: SceneSpec[] };
const TIMING = timing as number[];
export const TRAILER_TIMELINE = buildTimeline(SCRIPT.scenes, TIMING);
type S = TimedScene<SceneSpec>;

const STAGE = { left: 300, top: 60, width: 1320, height: 740 };
const lineAt = (scene: S, i: number) => scene.lines[Math.min(i, scene.lines.length - 1)].from;
const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => <div style={{ position: "absolute", ...STAGE }}>{children}</div>;
const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: C.white, borderRadius: 26, boxShadow: SHADOW, ...style }}>{children}</div>
);
const G: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: C.green }}>{children}</span>;

// ノートのロゴ（緑のリングノート＋AI）
export const NoteLogo: React.FC<{ size: number }> = ({ size }) => (
  <div style={{ position: "relative", width: size, height: size * 1.15 }}>
    <div style={{ position: "absolute", left: size * 0.12, top: 0, width: size * 0.88, height: size * 1.15, borderRadius: size * 0.14, background: GRAD, boxShadow: SHADOW }} />
    {[0.2, 0.42, 0.64, 0.86].map((y) => (
      <div key={y} style={{ position: "absolute", left: 0, top: size * y, width: size * 0.26, height: size * 0.08, borderRadius: size * 0.04, background: C.deep }} />
    ))}
    <div style={{ position: "absolute", left: size * 0.12, top: 0, width: size * 0.88, height: size * 1.15, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontWeight: 900, fontSize: size * 0.42, color: "#fff" }}>AI</div>
  </div>
);

const Hook: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const at = lineAt(scene, 1);
  const q = useSpring(6, { damping: 13 });
  const a = useSpring(at + 2, { damping: 12 });
  return (
    <Stage>
      {frame < at ? (
        <div style={{ position: "absolute", left: 0, top: 250, width: STAGE.width, textAlign: "center", opacity: q, transform: `scale(${0.9 + q * 0.1})` }}>
          <div style={text(64, C.sub)}>AI って気になるけど…</div>
          <div style={{ ...text(110, C.ink), marginTop: 10 }}>なんだか難しそう？</div>
        </div>
      ) : (
        <div style={{ position: "absolute", left: 0, top: 200, width: STAGE.width, display: "flex", justifyContent: "center", alignItems: "center", gap: 40, opacity: a, transform: `scale(${0.9 + a * 0.1})` }}>
          <NoteLogo size={200} />
          <div>
            <div style={text(40, C.green)}>AIを、今日から使える知識に。</div>
            <div style={{ ...text(92, C.ink), lineHeight: 1.15, whiteSpace: "nowrap", marginTop: 8 }}>
              <span style={{ background: `linear-gradient(transparent 62%, ${C.lemon} 62%)` }}>{SCRIPT.channelName}</span>
            </div>
          </div>
        </div>
      )}
    </Stage>
  );
};

const PILLARS = [
  { t: "AIの基本", s: "しくみ・使い方のコツを\nゼロからやさしく", tag: "横動画", img: "ai-basics-thumb.png" },
  { t: "ツール完全ガイド", s: "始め方・料金・注意点まで\n公式情報で解説", tag: "横動画", img: "codex-guide-thumb.png" },
  { t: "1分AIニュース", s: "新機能やニュースを1分で\n日本で使えるかも", tag: "ショート", img: "" },
];

const Pillars: React.FC<{ scene: S }> = ({ scene }) => {
  const at = lineAt(scene, 1);
  const dur = scene.lines[1].duration;
  const sp = PILLARS.map((_, i) => useSpring(at + 2 + (dur * 0.75 * i) / 3, { damping: 14 }));
  const t = useRise(0, 30);
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 10, width: STAGE.width, textAlign: "center", ...text(64, C.ink), ...t }}>
        届けるのは <G>3つ</G>
      </div>
      <div style={{ position: "absolute", left: 20, top: 130, width: 1280, display: "flex", gap: 26 }}>
        {PILLARS.map((p, i) => (
          <Card key={p.t} style={{ flex: 1, overflow: "hidden", opacity: 0.3 + sp[i] * 0.7, transform: `translateY(${(1 - sp[i]) * 30}px)`, border: `4px solid ${sp[i] > 0.5 ? C.green : C.white}` }}>
            <div style={{ height: 230, background: C.pale, display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
              {p.img ? (
                <Img src={ASSET(`media/${p.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
              ) : (
                <div style={{ width: 130, height: 210, borderRadius: 22, background: C.white, boxShadow: SHADOW, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 10 }}>
                  <Pill bg={C.deep} color={C.light} size={22}>NEWS</Pill>
                  <div style={text(36, C.green)}>1分</div>
                </div>
              )}
            </div>
            <div style={{ padding: "18px 24px 24px" }}>
              <Pill bg={p.tag === "ショート" ? C.deep : C.green} color={p.tag === "ショート" ? C.light : C.white} size={22}>
                {p.tag}
              </Pill>
              <div style={{ ...text(44, C.ink), marginTop: 10, whiteSpace: "nowrap" }}>{p.t}</div>
              <div style={{ ...text(26, C.sub, 700), marginTop: 6, whiteSpace: "pre-line", lineHeight: 1.45 }}>{p.s}</div>
            </div>
          </Card>
        ))}
      </div>
    </Stage>
  );
};

const Promise: React.FC<{ scene: S }> = ({ scene }) => {
  const a = useSpring(4, { damping: 14 });
  const b = useSpring(lineAt(scene, 1) + 2, { damping: 14 });
  const box = (n: string, t: string, s: string, v: number) => (
    <Card style={{ flex: 1, padding: "40px 40px 44px", opacity: 0.25 + v * 0.75, transform: `translateY(${(1 - v) * 30}px)`, border: `4px solid ${v > 0.5 ? C.green : C.white}` }}>
      <div style={text(34, C.green)}>約束 {n}</div>
      <div style={{ ...text(56, C.ink), marginTop: 8, whiteSpace: "nowrap" }}>{t}</div>
      <div style={{ ...text(28, C.sub, 700), marginTop: 12 }}>{s}</div>
    </Card>
  );
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 10, width: STAGE.width, textAlign: "center", ...text(64, C.ink) }}>
        このチャンネルの <G>約束</G>
      </div>
      <div style={{ position: "absolute", left: 40, top: 170, width: 1240, display: "flex", gap: 36 }}>
        {box("1", "公式情報で確認", "料金・機能・日付は公式ページで。時点も書きます", a)}
        {box("2", "日本で使えるか", "米国だけの機能は「日本はまだ」とはっきり", b)}
      </div>
    </Stage>
  );
};

const DAYS = ["月", "火", "水", "木", "金", "土", "日"];
const Schedule: React.FC<{ scene: S }> = ({ scene }) => {
  const dur = scene.lines[0].duration;
  const sat = useSpring(10, { damping: 13 });
  const shorts = useSpring(dur * 0.5, { damping: 13 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 10, width: STAGE.width, textAlign: "center", ...text(64, C.ink) }}>
        投稿 <G>スケジュール</G>
      </div>
      <div style={{ position: "absolute", left: 60, top: 160, width: 1200, display: "flex", gap: 16 }}>
        {DAYS.map((d, i) => {
          const isSat = i === 5;
          const isShort = i === 0 || i === 2 || i === 4;
          const v = isSat ? sat : isShort ? shorts : 0;
          return (
            <Card key={d} style={{ flex: 1, height: 360, padding: "18px 0", textAlign: "center", border: `4px solid ${v > 0.5 ? (isSat ? C.green : C.mint) : C.white}`, opacity: isSat || isShort ? 0.4 + v * 0.6 : 0.5 }}>
              <div style={text(42, i >= 5 ? C.green : C.ink)}>{d}</div>
              {isSat ? (
                <div style={{ marginTop: 40, opacity: sat, transform: `scale(${0.8 + sat * 0.2})` }}>
                  <div style={{ width: 120, height: 70, margin: "0 auto", borderRadius: 12, background: GRAD }} />
                  <div style={{ ...text(28, C.ink), marginTop: 14 }}>横動画</div>
                  <div style={text(36, C.green)}>19:00</div>
                </div>
              ) : isShort ? (
                <div style={{ marginTop: 30, opacity: shorts, transform: `scale(${0.8 + shorts * 0.2})` }}>
                  <div style={{ width: 54, height: 96, margin: "0 auto", borderRadius: 10, background: C.deep }} />
                  <div style={{ ...text(26, C.ink), marginTop: 12 }}>ショート</div>
                  <div style={text(34, C.green)}>18:00</div>
                </div>
              ) : null}
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

const Start: React.FC<{ scene: S }> = () => {
  const s = useSpring(4, { damping: 13 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 10, width: STAGE.width, textAlign: "center", ...text(60, C.ink) }}>
        はじめての人は <G>ここから</G>
      </div>
      <div style={{ position: "absolute", left: 300, top: 130, width: 720, opacity: s, transform: `scale(${0.9 + s * 0.1})` }}>
        <div style={{ borderRadius: 24, overflow: "hidden", boxShadow: SHADOW, border: `6px solid ${C.green}` }}>
          <Img src={ASSET("media/ai-basics-thumb.png")} style={{ width: "100%", display: "block" }} />
        </div>
        <div style={{ ...text(34, C.ink), textAlign: "center", marginTop: 16 }}>【超入門】生成AIってなに？</div>
      </div>
    </Stage>
  );
};

const Cta: React.FC<{ scene: S }> = () => {
  const frame = useCurrentFrame();
  const s = useSpring(4, { damping: 11 });
  const pulse = 1 + Math.sin(frame / 6) * 0.03;
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 120, width: STAGE.width, display: "flex", flexDirection: "column", alignItems: "center", gap: 40 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 30, opacity: s }}>
          <NoteLogo size={130} />
          <div style={{ ...text(80, C.ink), whiteSpace: "nowrap" }}>{SCRIPT.channelName}</div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 22, background: "#e5484d", borderRadius: 999, padding: "24px 60px 30px", boxShadow: SHADOW, transform: `scale(${s * pulse})` }}>
          <div style={{ width: 0, height: 0, borderTop: "20px solid transparent", borderBottom: "20px solid transparent", borderLeft: "32px solid #fff" }} />
          <div style={text(64, "#fff")}>チャンネル登録</div>
        </div>
      </div>
    </Stage>
  );
};

const SCENES: Record<SceneSpec["type"], React.FC<{ scene: S }>> = { hook: Hook, pillars: Pillars, promise: Promise, schedule: Schedule, start: Start, cta: Cta };

const Background: React.FC = () => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, #ffffff 0%, ${C.bg} 100%)` }}>
    <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(46,156,98,0.09) 2px, transparent 2px)", backgroundSize: "100% 56px", backgroundPosition: "0 18px" }} />
    <div style={{ position: "absolute", left: 250, top: 0, width: 3, height: 1080, background: "rgba(229,72,77,0.16)" }} />
  </AbsoluteFill>
);

const ProgressBar: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 8, background: "rgba(31,58,47,0.06)" }}>
      <div style={{ width: `${(frame / (durationInFrames - 1)) * 100}%`, height: "100%", background: GRAD }} />
    </div>
  );
};

const NameTag = (name: string, color: string) => (
  <div style={{ background: C.white, borderRadius: 12, padding: "4px 18px 7px", boxShadow: "0 4px 12px rgba(0,0,0,0.2)", border: `3px solid ${color}`, fontFamily: FONT, fontWeight: 900, fontSize: 26, color: C.ink }}>{name}</div>
);

export const ChannelTrailer: React.FC = () => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const fadeIn = spring({ frame, fps, config: { damping: 30 } });
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden", opacity: interpolate(fadeIn, [0, 1], [0.3, 1]) }}>
      <Background />
      {TRAILER_TIMELINE.scenes.map((scene, i) => {
        const Scene = SCENES[scene.type];
        return (
          <Sequence key={i} from={scene.from} durationInFrames={scene.end - scene.from} layout="none">
            <Scene scene={scene} />
          </Sequence>
        );
      })}
      <ProgressBar />
      <Subtitle lines={TRAILER_TIMELINE.lines} top={840} left={330} width={1260} maxFontSize={56} background="rgba(31,58,47,0.95)" highlight={C.light} renderName={NameTag} boxStyle={{ minHeight: 170, padding: "38px 36px 30px" }} />
      <Character id="metan" lines={TRAILER_TIMELINE.lines} envelope={envelope as number[][]} layout={{ x: 140, feetY: 1150, scale: 0.4, flip: false }} />
      <Character id="zundamon" lines={TRAILER_TIMELINE.lines} envelope={envelope as number[][]} layout={{ x: 1785, feetY: 1150, scale: 0.44, flip: true }} />
      <ShortAudio lines={TRAILER_TIMELINE.lines} total={TRAILER_TIMELINE.total} voice={(i) => ASSET(`voice/${String(i).padStart(3, "0")}.wav`)} bgmFile={SCRIPT.bgm.file} hasVoice={(i) => TIMING[i] !== undefined} />
    </AbsoluteFill>
  );
};
