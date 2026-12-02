import React from "react";
import { AbsoluteFill, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ShortAudio } from "../common/audio";
import { Character } from "../common/Character";
import { HAND, HandArrow, HandCircle, HandText, Marker, NOTE, NotebookPaper, Squiggle, Stamp, Sticky } from "../common/notebook";
import { Subtitle } from "../common/Subtitle";
import { FONT } from "../common/theme";
import { buildTimeline, Line, TimedScene } from "../common/timeline";
import envelope from "./envelope.json";
import script from "./script.json";
import timing from "./timing.json";

// =====================================================================
// 縦ショート：AIへの頼み方 Lv.1→Lv.3（「AIノート」演出の第1弾）
// 白い罫線ノートに、手書きで頼み方を書き、AIの返事を貼り、ハンコで判定する。
// =====================================================================

type SceneSpec = { type: "hook" | "level" | "summary"; chapter: string; level?: number; prompt?: string; reply?: string; grade?: string; lines: Line[] };
const SCRIPT = script as unknown as { bgm: { file: string }; scenes: SceneSpec[] };
const TIMING = timing as number[];
export const PROMPT_LEVELS_TIMELINE = buildTimeline(SCRIPT.scenes, TIMING);
type S = TimedScene<SceneSpec>;
const ASSET = (p: string) => staticFile(`shorts/prompt-levels/${p}`);
const lineAt = (scene: S, i: number) => scene.lines[Math.min(i, scene.lines.length - 1)].from;

const LV_COLOR = ["", NOTE.sticky[2], NOTE.sticky[0], NOTE.sticky[1]];
const GRADE_COLOR: Record<string, string> = { "△": "#d98a1f", "○": NOTE.blue, "◎": NOTE.red };

// ---------------- 見出し（ノートのタイトル＋右端のインデックス付箋） ----------------

const Heading: React.FC = () => {
  const frame = useCurrentFrame();
  const cur = [...PROMPT_LEVELS_TIMELINE.scenes].reverse().find((s) => s.from <= frame) ?? PROMPT_LEVELS_TIMELINE.scenes[0];
  const lv = cur.level ?? (cur.type === "summary" ? 4 : 0);
  return (
    <>
      <div style={{ position: "absolute", left: 140, top: 120 }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 26, color: NOTE.green, letterSpacing: "0.1em" }}>ずんだもんのAIノート No.07</div>
        <div style={{ position: "relative", marginTop: 4 }}>
          <HandText at={2} size={70} cps={30}>
            AIへの頼み方
          </HandText>
          <Squiggle x={0} y={92} w={470} at={14} />
        </div>
      </div>
      {/* 右端のインデックス付箋 Lv.1〜3 */}
      {[1, 2, 3].map((n) => {
        const on = lv === n;
        const done = lv > n;
        return (
          <div
            key={n}
            style={{
              position: "absolute",
              right: on ? 0 : -30,
              top: 120 + (n - 1) * 84,
              width: 170,
              height: 70,
              background: LV_COLOR[n],
              borderRadius: "14px 0 0 14px",
              boxShadow: on ? "0 6px 14px rgba(0,0,0,0.15)" : "0 2px 6px rgba(0,0,0,0.08)",
              display: "flex",
              alignItems: "center",
              paddingLeft: 22,
              fontFamily: HAND,
              fontWeight: 600,
              fontSize: 36,
              color: NOTE.ink,
              opacity: on ? 1 : done ? 0.75 : 0.5,
              transition: "none",
            }}
          >
            Lv.{n}
            {done ? <span style={{ marginLeft: 10, color: NOTE.green, fontFamily: FONT, fontWeight: 900, fontSize: 28 }}>✓</span> : null}
          </div>
        );
      })}
    </>
  );
};

// ---------------- つかみ ----------------

const Hook: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const at = lineAt(scene, 1);
  return (
    <div style={{ position: "absolute", left: 0, top: 380, width: 1080, height: 680 }}>
      <div style={{ position: "absolute", left: 150, top: 30 }}>
        <HandText at={4} size={92} cps={14}>
          AIの答え、
        </HandText>
        <div style={{ position: "relative", marginTop: 10 }}>
          <HandText at={18} size={130} cps={8} color={NOTE.pencil}>
            微妙…？
          </HandText>
          {frame >= at ? (
            <svg style={{ position: "absolute", left: -10, top: 70, overflow: "visible" }} width={10} height={10}>
              <path d="M 0 0 L 420 -10" stroke={NOTE.red} strokeWidth={9} strokeLinecap="round" strokeDasharray={430} strokeDashoffset={430 * (1 - interpolate(frame, [at, at + 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }))} />
            </svg>
          ) : null}
        </div>
      </div>
      <div style={{ position: "absolute", left: 380, top: 330 }}>
        <Sticky at={at + 6} width={560} rotate={-4}>
          <div style={{ fontFamily: HAND, fontWeight: 600, fontSize: 40, color: NOTE.ink }}>頼み方を</div>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 92, color: NOTE.ink, lineHeight: 1.1 }}>
            <Marker at={at + 20}>Lv.3</Marker> にする
          </div>
        </Sticky>
      </div>
      <HandArrow x1={300} y1={420} x2={360} y2={480} at={at + 14} color={NOTE.green} />
    </div>
  );
};

// ---------------- レベル（頼み方 → AIの返事 → 判定） ----------------

const Level: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = scene.level!;
  const promptAt = 6;
  const replyAt = Math.min(lineAt(scene, 1) - 10, 50);
  const gradeAt = lineAt(scene, 1) + 4;
  const card = spring({ frame: frame - replyAt, fps, config: { damping: 15 } });
  const promptLines = scene.prompt!.split("\n").length;
  const replyChars = Math.floor(Math.max(0, frame - replyAt - 4) * 3.2);
  const reply = scene.reply!;
  const fs = n === 3 ? 33 : 40;
  return (
    <div style={{ position: "absolute", left: 0, top: 370, width: 1080, height: 700 }}>
      {/* レベル番号 */}
      <div style={{ position: "absolute", left: 140, top: 0, display: "flex", alignItems: "center", gap: 18 }}>
        <div style={{ background: LV_COLOR[n], padding: "6px 22px 10px", fontFamily: FONT, fontWeight: 900, fontSize: 44, color: NOTE.ink, transform: "rotate(-2deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.12)" }}>Lv.{n}</div>
        <div style={{ fontFamily: HAND, fontWeight: 600, fontSize: 40, color: NOTE.pencil }}>{["", "一言だけ", "相手と目的を足す", "条件も渡す"][n]}</div>
      </div>
      {/* 頼み方（手書き） */}
      <div style={{ position: "absolute", left: 150, top: 96, width: 820 }}>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 24, color: NOTE.green, marginBottom: 4 }}>あなたの頼み方</div>
        <HandText at={promptAt} size={promptLines > 2 ? 46 : 72} cps={26}>
          {(n === 3 ? "（Lv.2 の内容）\n" : "") + scene.prompt!}
        </HandText>
      </div>
      {/* AIの返事（貼り付けたメモ） */}
      <div
        style={{
          position: "absolute",
          left: 150,
          top: n === 1 ? 300 : n === 2 ? 340 : 380,
          width: 760,
          background: "#ffffff",
          border: "2px solid #d9e3dc",
          borderRadius: 18,
          padding: "18px 24px 20px",
          boxShadow: "0 8px 20px rgba(30,40,30,0.10)",
          transform: `translateY(${(1 - card) * 30}px) rotate(${n === 2 ? 1 : -1}deg)`,
          opacity: frame >= replyAt ? card : 0,
        }}
      >
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 20, color: "#7b8a82", marginBottom: 6 }}>AIの返事（イメージ）</div>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: fs, color: NOTE.ink, lineHeight: 1.45, whiteSpace: "pre-wrap", minHeight: fs * 1.45 * 2 }}>
          {reply.slice(0, replyChars)}
          <span style={{ opacity: 0 }}>{reply.slice(replyChars)}</span>
        </div>
      </div>
      {/* 判定のハンコ */}
      <div style={{ position: "absolute", right: 50, top: n === 1 ? 330 : n === 2 ? 400 : 500 }}>
        <Stamp at={gradeAt} label={scene.grade!} color={GRADE_COLOR[scene.grade!]} size={170} />
      </div>
      {n === 1 && frame >= gradeAt + 6 ? <HandCircle x={130} y={118} w={420} h={120} at={gradeAt + 6} color={NOTE.red} /> : null}
      {n === 3 && frame >= gradeAt + 8 ? <HandArrow x1={930} y1={660} x2={870} y2={590} at={gradeAt + 8} color={NOTE.red} /> : null}
    </div>
  );
};

// ---------------- まとめ：付箋3枚 ----------------

const Summary: React.FC<{ scene: S }> = ({ scene }) => {
  const dur = scene.lines[0].duration;
  const items = [
    { t: "相手", s: "だれに？", c: NOTE.sticky[2] },
    { t: "目的", s: "何のために？", c: NOTE.sticky[0] },
    { t: "条件", s: "長さ・口調・情報", c: NOTE.sticky[1] },
  ];
  return (
    <div style={{ position: "absolute", left: 0, top: 380, width: 1080, height: 700 }}>
      <div style={{ position: "absolute", left: 150, top: 0 }}>
        <HandText at={2} size={72} cps={20}>
          書くのはこの3つだけ
        </HandText>
      </div>
      {items.map((it, i) => (
        <div key={it.t} style={{ position: "absolute", left: 130 + i * 290, top: 140 + (i % 2) * 40 }}>
          <Sticky at={8 + (dur * 0.7 * i) / 3} width={270} color={it.c} rotate={[-5, 3, -2][i]}>
            <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 72, color: NOTE.ink, textAlign: "center" }}>{it.t}</div>
            <div style={{ fontFamily: HAND, fontWeight: 600, fontSize: 26, color: NOTE.pencil, textAlign: "center", marginTop: 4, whiteSpace: "nowrap" }}>{it.s}</div>
          </Sticky>
        </div>
      ))}
      <div style={{ position: "absolute", left: 330, top: 470 }}>
        <Stamp at={lineAt(scene, 1) + 4} label="保存" color={NOTE.green} size={170} rotate={8} />
      </div>
    </div>
  );
};

const SCENES: Record<SceneSpec["type"], React.FC<{ scene: S }>> = { hook: Hook, level: Level, summary: Summary };

// テロップの話者名：手書き風ラベル
const NameTag = (name: string, color: string) => (
  <div style={{ background: NOTE.paper, borderRadius: 8, padding: "2px 16px 6px", boxShadow: "0 3px 8px rgba(0,0,0,0.2)", borderBottom: `5px solid ${color}`, fontFamily: HAND, fontWeight: 600, fontSize: 30, color: NOTE.ink }}>{name}</div>
);

export const PromptLevelsShort: React.FC = () => (
  <AbsoluteFill style={{ background: NOTE.paper, overflow: "hidden" }}>
    <NotebookPaper width={1080} height={1920} />
    <Heading />
    {PROMPT_LEVELS_TIMELINE.scenes.map((scene, i) => {
      const Scene = SCENES[scene.type];
      return (
        <Sequence key={i} from={scene.from} durationInFrames={scene.end - scene.from} layout="none">
          <Scene scene={scene} />
        </Sequence>
      );
    })}
    <Subtitle lines={PROMPT_LEVELS_TIMELINE.lines} top={1108} background="rgba(31,58,47,0.95)" highlight={NOTE.marker} renderName={NameTag} />
    <Character id="metan" lines={PROMPT_LEVELS_TIMELINE.lines} envelope={envelope as number[][]} />
    <Character id="zundamon" lines={PROMPT_LEVELS_TIMELINE.lines} envelope={envelope as number[][]} />
    <ShortAudio
      lines={PROMPT_LEVELS_TIMELINE.lines}
      total={PROMPT_LEVELS_TIMELINE.total}
      voice={(i) => ASSET(`voice/${String(i).padStart(3, "0")}.wav`)}
      bgmFile={SCRIPT.bgm.file}
      hasVoice={(i) => TIMING[i] !== undefined}
    />
  </AbsoluteFill>
);
