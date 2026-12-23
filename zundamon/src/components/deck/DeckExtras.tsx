import React from "react";
import { Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

// デッキ用の追加パーツ：実演画面（録画・スクショ）のズーム／ハイライト、くじ引き図解、章タイトル。

type Rect = [number, number, number, number]; // 画面に対する割合 [x, y, w, h]

export type ScreenVisual = {
  type: "screen";
  title?: string;
  video?: string; // public/ からのパス
  still: string; // 動画が終わったあと・画像のみのときに出す画像
  url?: string;
  aspect?: number; // 幅/高さ（既定 16/9）
};

export type ScreenLine = {
  videoAt: number; // この行の頭での動画の位置（秒）
  videoDur?: number; // 動画の長さ（秒）
  focus?: Rect | null;
  prevFocus?: Rect | null;
  marks?: { r: Rect; label?: string; tone?: "accent" | "sub" }[];
  quote?: { text: string; src?: string; pos?: "top" | "bottom" };
  markDelay?: number;
  fresh: boolean;
};

const COLORS = { accent: "#3F7D4E", sub: "#B0407A", ink: "#26232E", muted: "#7A7585", line: "#DCD9E2" };

const ease = (frame: number, from: number, dur: number) =>
  interpolate(frame, [from, from + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.33, 0, 0.2, 1) });

export const ScreenBody: React.FC<{ visual: ScreenVisual; line: ScreenLine; box: { width: number; height: number } }> = ({ visual, line, box }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const bar = 46;
  const aspect = visual.aspect ?? 16 / 9;
  const h = Math.min(box.height - bar, box.width / aspect);
  const w = h * aspect;

  // カメラ：録画（1600×900 の層）を窓 w×h に映す。注目枠が窓に収まる倍率で、中心を合わせる
  const LW = 1600;
  const LH = 900;
  const full: Rect = [0, 0, 1, 1];
  const from = line.prevFocus ?? full;
  const to = line.focus ?? full;
  const p = ease(frame, 4, 22);
  const cur = from.map((v, i) => v + (to[i] - v) * p) as Rect;
  const s0 = Math.max(w / LW, h / LH);
  const scale = Math.max(s0, Math.min(w / (cur[2] * LW), h / (cur[3] * LH)));
  const cx = (cur[0] + cur[2] / 2) * LW * scale;
  const cy = (cur[1] + cur[3] / 2) * LH * scale;
  const tx = Math.min(0, Math.max(w - LW * scale, w / 2 - cx));
  const ty = Math.min(0, Math.max(h - LH * scale, h / 2 - cy));
  const remain = line.videoDur !== undefined ? Math.max(0, line.videoDur - line.videoAt) : 999;
  const videoFrames = Math.min(durationInFrames, Math.floor(remain * fps));

  return (
    <div style={{ width: w, margin: "0 auto", borderRadius: 18, overflow: "hidden", border: `2px solid ${COLORS.line}`, background: "#fff" }}>
      <div style={{ height: bar, background: "#EDEBF1", display: "flex", alignItems: "center", gap: 10, padding: "0 18px" }}>
        {["#E66A5C", "#E8B84A", "#5DB66A"].map((c) => (
          <div key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />
        ))}
        {visual.url ? (
          <div style={{ marginLeft: 16, flex: 1, background: "#fff", borderRadius: 8, padding: "4px 16px", fontSize: 20, fontWeight: 500, color: COLORS.muted }}>{visual.url}</div>
        ) : null}
      </div>
      <div style={{ position: "relative", width: w, height: h, overflow: "hidden", background: "#fff" }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: LW, height: LH, transform: `translate(${tx}px, ${ty}px) scale(${scale})`, transformOrigin: "0 0" }}>
          <Img src={staticFile(visual.still)} style={{ position: "absolute", inset: 0, width: LW, height: LH }} />
          {visual.video && videoFrames > 0 ? (
            <Sequence durationInFrames={videoFrames} layout="none">
              <OffthreadVideo
                src={staticFile(visual.video)}
                startFrom={Math.round(line.videoAt * fps)}
                muted
                style={{ position: "absolute", inset: 0, width: LW, height: LH }}
              />
            </Sequence>
          ) : null}
          {(line.marks ?? []).map((m, i) => (
            <Mark key={i} r={m.r} w={LW} h={LH} delay={14 + Math.round((line.markDelay ?? 0) * fps) + i * 8} tone={m.tone} label={m.label} scale={scale} />
          ))}
        </div>
        {line.quote ? <Quote quote={line.quote} /> : null}
      </div>
    </div>
  );
};

const Mark: React.FC<{ r: Rect; w: number; h: number; delay: number; tone?: string; label?: string; scale: number }> = ({ r, w, h, delay, tone, label, scale }) => {
  const frame = useCurrentFrame();
  const p = ease(frame, delay, 14);
  const color = tone === "accent" ? COLORS.accent : "#E5484D";
  const x = r[0] * w;
  const y = r[1] * h;
  const rw = r[2] * w;
  const rh = r[3] * h;
  const per = 2 * (rw + rh);
  const sw = 6 / scale;
  const lp = ease(frame, delay + 10, 10);
  return (
    <>
      <svg style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} width={w} height={h}>
        <rect x={x} y={y} width={rw} height={rh} rx={10 / scale} fill={`rgba(255,230,0,${0.18 * p})`} stroke={color} strokeWidth={sw} strokeDasharray={per} strokeDashoffset={per * (1 - p)} />
      </svg>
      {label ? (
        <div
          style={{
            position: "absolute",
            left: x,
            top: y + rh + 10 / scale,
            transform: `scale(${(1 / scale) * (0.7 + 0.3 * lp)})`,
            transformOrigin: "0 0",
            opacity: lp,
            background: color,
            color: "#fff",
            fontWeight: 700,
            fontSize: 34,
            padding: "6px 18px",
            borderRadius: 10,
            whiteSpace: "nowrap",
          }}
        >
          {label}
        </div>
      ) : null}
    </>
  );
};

const Quote: React.FC<{ quote: { text: string; src?: string; pos?: "top" | "bottom" } }> = ({ quote }) => {
  const frame = useCurrentFrame();
  const p = ease(frame, 18, 14);
  return (
    <div
      style={{
        position: "absolute",
        left: 40,
        right: 40,
        ...(quote.pos === "top" ? { top: 24 } : { bottom: 30 }),
        opacity: p,
        transform: `translateY(${(1 - p) * (quote.pos === "top" ? -30 : 30)}px)`,
        background: "rgba(38,35,46,0.92)",
        color: "#fff",
        borderRadius: 16,
        padding: "22px 30px",
        borderLeft: `10px solid ${COLORS.accent}`,
      }}
    >
      <div style={{ fontWeight: 700, fontSize: 36, lineHeight: 1.45, whiteSpace: "pre-line" }}>{quote.text}</div>
      {quote.src ? <div style={{ fontWeight: 500, fontSize: 22, marginTop: 8, color: "#C9C5D3" }}>{quote.src}</div> : null}
    </div>
  );
};

// ---- くじ引き図解：候補から1つ選ばれる様子を回して見せる ----

export type TokensVisual = {
  type: "tokens";
  title?: string;
  prefix: string;
  cands: { w: string; p: number }[];
  runs: { pick: string; result: string }[];
  note?: string;
};

export const TokensBody: React.FC<{ visual: TokensVisual; reveal: number; prevReveal: number }> = ({ visual, reveal, prevReveal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cands = visual.cands;
  const run = Math.min(reveal, visual.runs.length); // 何回目まで引いたか
  const spinning = run > prevReveal && run > 0;
  const pickIdx = run > 0 ? cands.findIndex((c) => c.w === visual.runs[run - 1].pick) : -1;
  // 回転：だんだん遅くなって pickIdx で止まる
  const SPIN = 46;
  const steps = cands.length * 3 + pickIdx;
  let hi = pickIdx;
  let landed = true;
  if (spinning) {
    const t = Math.min(1, Math.max(0, (frame - 6) / SPIN));
    const eased = 1 - Math.pow(1 - t, 3);
    hi = Math.floor(eased * steps) % cands.length;
    landed = t >= 1;
  }
  const landFrame = 6 + SPIN;
  const pop = spinning ? spring({ frame: frame - landFrame, fps, config: { damping: 10, stiffness: 200 } }) : 1;
  const max = Math.max(...cands.map((c) => c.p));
  return (
    <div style={{ display: "flex", gap: 48, alignItems: "center" }}>
      <div style={{ width: 300, textAlign: "center" }}>
        <div style={{ fontSize: 26, fontWeight: 500, color: COLORS.muted }}>ここまでの文</div>
        <div style={{ marginTop: 12, fontSize: 64, fontWeight: 700, background: "#fff", border: `2px solid ${COLORS.line}`, borderRadius: 18, padding: "18px 0" }}>{visual.prefix}</div>
        <div style={{ marginTop: 18, fontSize: 56, color: COLORS.muted, fontWeight: 700 }}>↓</div>
        <div style={{ fontSize: 26, fontWeight: 500, color: COLORS.muted }}>次の言葉をくじ引き</div>
      </div>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 16 }}>
        {cands.map((c, i) => {
          const on = run > 0 && i === hi;
          const chosen = on && landed;
          return (
            <div
              key={c.w}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 22,
                background: on ? (chosen ? "#FFF6C7" : "#F1F7F1") : "#fff",
                border: `3px solid ${on ? (chosen ? "#E5A800" : COLORS.accent) : COLORS.line}`,
                borderRadius: 16,
                padding: "12px 24px",
                transform: chosen ? `scale(${1 + 0.05 * pop})` : undefined,
              }}
            >
              <div style={{ width: 210, fontSize: 40, fontWeight: 700 }}>{c.w}</div>
              <div style={{ flex: 1, height: 30, background: "#EEECF2", borderRadius: 6, overflow: "hidden" }}>
                <div style={{ width: `${(c.p / max) * 100}%`, height: "100%", background: i === 0 ? COLORS.accent : COLORS.sub, opacity: 0.8 }} />
              </div>
              <div style={{ width: 90, textAlign: "right", fontSize: 32, fontWeight: 700, color: COLORS.muted }}>{c.p}%</div>
            </div>
          );
        })}
        <div style={{ marginTop: 10, display: "flex", gap: 16, minHeight: 64 }}>
          {visual.runs.slice(0, run).map((r, i) => {
            const isNew = spinning && i === run - 1;
            const op = isNew ? ease(frame, landFrame, 10) : 1;
            return (
              <div key={i} style={{ flex: 1, opacity: op, background: "#fff", border: `2px solid ${COLORS.line}`, borderRadius: 14, padding: "10px 16px" }}>
                <div style={{ fontSize: 20, fontWeight: 700, color: COLORS.accent }}>{i + 1}回目</div>
                <div style={{ fontSize: 28, fontWeight: 700, whiteSpace: "nowrap" }}>{r.result}</div>
              </div>
            );
          })}
        </div>
      </div>
      {spinning ? (
        <>
          <Sequence from={6} durationInFrames={SPIN} layout="none">
            <Audio src={staticFile("se/drum-roll1.mp3")} volume={0.25} />
          </Sequence>
          <Sequence from={landFrame} layout="none">
            <Audio src={staticFile("se/pa1.mp3")} volume={0.4} />
          </Sequence>
        </>
      ) : null}
    </div>
  );
};

// ---- 章タイトル（帯が横切る） ----

export const ChapterCard: React.FC<{ no: number; title: string; color: string; area: { left: number; top: number; width: number; height: number } }> = ({ no, title, color, area }) => {
  const frame = useCurrentFrame();
  const inP = ease(frame, 0, 10);
  const outP = ease(frame, 34, 10);
  if (frame > 46) return null;
  const x = (1 - inP) * -110 + outP * 110; // % 単位
  return (
    <div style={{ position: "absolute", ...area, overflow: "hidden", borderRadius: 28, pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: color,
          transform: `translateX(${x}%)`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          color: "#fff",
        }}
      >
        <div style={{ fontSize: 40, fontWeight: 700, letterSpacing: 8, opacity: 0.85 }}>CHAPTER {String(no).padStart(2, "0")}</div>
        <div style={{ fontSize: 88, fontWeight: 700, marginTop: 10 }}>{title}</div>
      </div>
      <Audio src={staticFile("se/sceneswitch1.mp3")} volume={0.35} />
    </div>
  );
};

// ---- トークン分割図：色つきのかたまりを順に並べる ----

export type SplitVisual = { type: "split"; title?: string; pieces: string[]; hl?: number[]; stats?: string; note?: string };
const PASTEL = ["#D3C6F1", "#C3EBC9", "#F7DAA8", "#F6B3B3", "#ADDDF3"];

export const SplitBody: React.FC<{ visual: SplitVisual; fresh: boolean }> = ({ visual, fresh }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = visual.pieces.length;
  const hlAt = fresh ? 8 + n * 4 + 20 : 0;
  const hp = ease(frame, hlAt, 12);
  return (
    <div style={{ textAlign: "center" }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 10, rowGap: 22 }}>
        {visual.pieces.map((t, i) => {
          const pp = fresh ? spring({ frame: frame - 8 - i * 4, fps, config: { damping: 12, stiffness: 200 } }) : 1;
          const hl = (visual.hl ?? []).includes(i);
          return (
            <div
              key={i}
              style={{
                background: PASTEL[i % PASTEL.length],
                fontSize: 76,
                fontWeight: 700,
                padding: "10px 16px",
                borderRadius: 12,
                opacity: Math.min(1, pp * 1.5),
                transform: `translateY(${(1 - pp) * 30}px) scale(${hl ? 1 + 0.08 * hp : 1})`,
                outline: hl ? `${6 * hp}px solid #E5484D` : undefined,
                outlineOffset: 4,
              }}
            >
              {t}
            </div>
          );
        })}
      </div>
      {visual.stats ? <div style={{ marginTop: 44, fontSize: 40, fontWeight: 700, color: COLORS.accent, opacity: fresh ? ease(frame, 8 + n * 4, 10) : 1 }}>{visual.stats}</div> : null}
      {fresh && (visual.hl ?? []).length ? (
        <Sequence from={hlAt} layout="none">
          <Audio src={staticFile("se/pa1.mp3")} volume={0.35} />
        </Sequence>
      ) : null}
    </div>
  );
};

// ---- 実際の画面を並べる ----

export type ShotsVisual = { type: "shots"; title?: string; items: { image: string; head: string; big: string; tone?: string }[]; note?: string };

export const ShotsBody: React.FC<{ visual: ShotsVisual; reveal: number; prevReveal: number }> = ({ visual, reveal, prevReveal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 22 }}>
      {visual.items.map((it, i) => {
        if (i >= reveal) return <div key={i} style={{ height: 170 }} />;
        const isNew = i >= prevReveal;
        const p = isNew ? spring({ frame: frame - 4 - (i - prevReveal) * 8, fps, config: { damping: 14, stiffness: 160 } }) : 1;
        const color = it.tone === "sub" ? COLORS.sub : COLORS.accent;
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 30, opacity: Math.min(1, p * 1.4), transform: `translateX(${(1 - p) * 80}px)` }}>
            <div style={{ width: 260, textAlign: "center" }}>
              <span style={{ background: color, color: "#fff", fontWeight: 700, fontSize: 28, borderRadius: 999, padding: "4px 18px" }}>{it.head}</span>
              <div style={{ fontSize: 76, fontWeight: 700, color, marginTop: 4 }}>{it.big}</div>
            </div>
            <div style={{ flex: 1, background: "#fff", borderRadius: 16, border: `2px solid ${COLORS.line}`, overflow: "hidden" }}>
              <Img src={staticFile(it.image)} style={{ height: 170, display: "block" }} />
            </div>
          </div>
        );
      })}
    </div>
  );
};
