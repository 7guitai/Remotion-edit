import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AccentTone, NarrationChunk } from "../types";
import { COLORS, FONTS, TONES } from "../theme";

// Frame at which narration chunk `at` starts (fallback: staggered by index)
export const atFrame = (narration: NarrationChunk[], at: number | undefined, idx: number) => {
  if (at === undefined || at === null) return 8 + idx * 12;
  const c = narration[Math.max(0, Math.min(narration.length - 1, at))];
  return c ? c.startFrame : 8 + idx * 12;
};

const usePop = (start: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: Math.max(0, frame - start), fps, config: { damping: 15, stiffness: 140 } });
};

const jp: React.CSSProperties = { wordBreak: "keep-all", overflowWrap: "anywhere" };

// ---------------- BigStatement ----------------
export interface BigStatementData {
  kicker?: string;
  text: string;
  sub?: string;
  tone?: AccentTone;
  subAt?: number;
}

export const BigStatement: React.FC<{ data: BigStatementData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const tone = TONES[data.tone ?? "sky"];
  const p = usePop(4);
  const subStart = atFrame(narration, data.subAt ?? (narration.length > 1 ? 1 : undefined), 2);
  const ps = usePop(subStart);
  // gentle push-in for the whole scene
  const zoom = interpolate(frame, [0, 600], [1, 1.04], { extrapolateRight: "clamp" });
  const underline = interpolate(frame, [10, 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", top: 150, bottom: 170, left: 140, right: 140, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 28, transform: `scale(${zoom})` }}>
      {data.kicker && (
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: tone.text, backgroundColor: tone.bg, border: `1.5px solid ${tone.stroke}`, borderRadius: 999, padding: "8px 28px", opacity: p }}>
          {data.kicker}
        </div>
      )}
      <div style={{ position: "relative", opacity: p, transform: `translateY(${interpolate(p, [0, 1], [18, 0])}px)` }}>
        <div style={{ fontFamily: FONTS.black, fontWeight: 900, fontSize: 84, lineHeight: 1.28, color: COLORS.ink, textAlign: "center", whiteSpace: "pre-line", ...jp }}>
          {data.text}
        </div>
        <div style={{ height: 10, marginTop: 14, backgroundColor: tone.bg, border: `1.5px solid ${tone.stroke}`, borderRadius: 6, transformOrigin: "left", transform: `scaleX(${underline})` }} />
      </div>
      {data.sub && (
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 36, color: COLORS.muted, textAlign: "center", maxWidth: 1300, lineHeight: 1.45, whiteSpace: "pre-line", opacity: ps, transform: `translateY(${interpolate(ps, [0, 1], [12, 0])}px)`, ...jp }}>
          {data.sub}
        </div>
      )}
    </div>
  );
};

// ---------------- Timeline ----------------
export interface TimelineEvent {
  year: string;
  label: string;
  sub?: string;
  tone?: AccentTone;
  at?: number;
}
export interface TimelineData {
  events: TimelineEvent[];
  highlight?: number;
}

export const Timeline: React.FC<{ data: TimelineData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = data.events.length;
  const left = 330;
  const right = 1590;
  const axisY = 520;
  const lastStart = atFrame(narration, data.events[n - 1]?.at, n - 1);
  const axisP = interpolate(frame, [4, Math.max(30, lastStart + 10)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={left - 40} y1={axisY} x2={left - 40 + (right - left + 80) * axisP} y2={axisY} stroke={COLORS.ink} strokeWidth={3} />
        <polygon points={`${right + 52},${axisY} ${right + 36},${axisY - 9} ${right + 36},${axisY + 9}`} fill={COLORS.ink} opacity={axisP > 0.98 ? 1 : 0} />
      </svg>
      {data.events.map((ev, i) => {
        const x = n === 1 ? (left + right) / 2 : left + ((right - left) * i) / (n - 1);
        const start = atFrame(narration, ev.at, i);
        const p = spring({ frame: Math.max(0, frame - start), fps, config: { damping: 15, stiffness: 140 } });
        const tone = TONES[ev.tone ?? "sky"];
        const up = i % 2 === 0;
        const hi = data.highlight === i;
        const cardW = Math.min(330, (right - left) / Math.max(1, n - 1) + 120);
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x - 13, top: axisY - 13, width: 26, height: 26, borderRadius: 13, backgroundColor: hi ? tone.stroke : COLORS.white, border: `3px solid ${tone.stroke}`, transform: `scale(${p})` }} />
            <div style={{ position: "absolute", left: x - 1, top: up ? axisY - 60 : axisY + 14, width: 2, height: 46 * p, backgroundColor: tone.stroke }} />
            <div style={{ position: "absolute", left: x - cardW / 2, width: cardW, top: up ? undefined : axisY + 64, bottom: up ? 1080 - axisY + 64 : undefined, display: "flex", flexDirection: "column", alignItems: "center", opacity: p, transform: `translateY(${interpolate(p, [0, 1], [up ? 14 : -14, 0])}px)` }}>
              <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 24, color: tone.text, backgroundColor: tone.bg, border: `1.5px solid ${tone.stroke}`, borderRadius: 6, padding: "4px 14px", marginBottom: 10, whiteSpace: "nowrap" }}>{ev.year}</div>
              <div style={{ backgroundColor: COLORS.white, border: `${hi ? 3 : 2}px solid ${tone.stroke}`, borderRadius: 10, padding: "14px 18px", width: "100%", boxSizing: "border-box", boxShadow: "0 4px 0 rgba(42,39,36,0.08)", textAlign: "center" }}>
                <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 29, color: COLORS.ink, lineHeight: 1.3, ...jp }}>{ev.label}</div>
                {ev.sub && <div style={{ fontFamily: FONTS.sans, fontSize: 22, color: COLORS.muted, marginTop: 6, lineHeight: 1.35, ...jp, whiteSpace: "pre-line" }}>{ev.sub}</div>}
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

// ---------------- StepTrace ----------------
export interface StepRow {
  expr: string;
  note?: string;
  tone?: AccentTone;
  at?: number;
}
export interface StepTraceData {
  title?: string;
  rows: StepRow[];
  result?: { text: string; at?: number; tone?: AccentTone };
}

export const StepTrace: React.FC<{ data: StepTraceData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rows = data.rows;
  const big = rows.length <= 4;
  const resStart = data.result ? atFrame(narration, data.result.at, rows.length + 1) : 0;
  const pr = spring({ frame: Math.max(0, frame - resStart), fps, config: { damping: 12, stiffness: 160 } });
  // index of the most recently revealed row (for highlight)
  let current = -1;
  rows.forEach((r, i) => {
    if (frame >= atFrame(narration, r.at, i)) current = i;
  });
  return (
    <div style={{ position: "absolute", top: 140, bottom: 160, left: 220, right: 220, display: "flex", flexDirection: "column", justifyContent: "center", gap: big ? 22 : 14 }}>
      {data.title && (
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: COLORS.muted, textAlign: "center", marginBottom: 6 }}>{data.title}</div>
      )}
      {rows.map((r, i) => {
        const start = atFrame(narration, r.at, i);
        const p = spring({ frame: Math.max(0, frame - start), fps, config: { damping: 15, stiffness: 140 } });
        const tone = TONES[r.tone ?? "sky"];
        const active = i === current && !(data.result && frame >= resStart);
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 22, opacity: p * (active || current < 0 ? 1 : 0.62) + (1 - p) * 0, transform: `translateX(${interpolate(p, [0, 1], [-24, 0])}px)` }}>
            <div style={{ width: 54, height: 54, borderRadius: 27, backgroundColor: active ? tone.stroke : tone.bg, border: `2px solid ${tone.stroke}`, color: active ? COLORS.white : tone.text, fontFamily: FONTS.mono, fontSize: 26, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>{i + 1}</div>
            <div style={{ flex: 1, backgroundColor: COLORS.white, border: `${active ? 3 : 2}px solid ${tone.stroke}`, borderRadius: 10, padding: big ? "18px 28px" : "12px 26px", display: "flex", alignItems: "center", justifyContent: "space-between", gap: 20, boxShadow: "0 4px 0 rgba(42,39,36,0.08)" }}>
              <span style={{ fontFamily: FONTS.mono, fontSize: big ? 46 : 38, color: COLORS.ink, fontWeight: 500, whiteSpace: "nowrap" }}>{r.expr}</span>
              {r.note && <span style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: big ? 28 : 25, color: tone.text, backgroundColor: tone.bg, borderRadius: 6, padding: "6px 14px", ...jp }}>{r.note}</span>}
            </div>
          </div>
        );
      })}
      {data.result && (
        <div style={{ alignSelf: "center", marginTop: 10, fontFamily: FONTS.black, fontWeight: 900, fontSize: 52, color: TONES[data.result.tone ?? "mint"].text, backgroundColor: TONES[data.result.tone ?? "mint"].bg, border: `2.5px solid ${TONES[data.result.tone ?? "mint"].stroke}`, borderRadius: 12, padding: "10px 40px", opacity: pr, transform: `scale(${interpolate(pr, [0, 1], [0.8, 1])})` }}>
          {data.result.text}
        </div>
      )}
    </div>
  );
};

// ---------------- BruteCount ----------------
export interface BruteCountData {
  a: number;
  b: number;
  from: number;
  to: number;
  startAt?: number;
  question?: string;
}

export const BruteCount: React.FC<{ data: BruteCountData; narration: NarrationChunk[]; dur: number }> = ({ data, narration, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const start = atFrame(narration, data.startAt ?? 1, 1);
  const end = Math.max(start + 30, dur - 40);
  const total = data.from - data.to + 1;
  // ease-in: slow at first so viewers see the idea, then fast
  const t = interpolate(frame, [start, end], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eased = t * t;
  const tried = frame < start ? 0 : Math.max(1, Math.round(eased * total));
  const current = data.from - tried + 1;
  const done = tried >= total;
  const qp = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 15, stiffness: 140 } });
  const cols = 12;
  const rows = 5;
  const windowSize = cols * rows;
  const firstShown = Math.max(data.to, current) ; // current is the latest tried
  const cells: number[] = [];
  for (let i = 0; i < Math.min(tried, windowSize); i++) cells.push(firstShown + Math.min(tried, windowSize) - 1 - i);
  const dp = spring({ frame: Math.max(0, frame - end), fps, config: { damping: 11, stiffness: 160 } });
  return (
    <div style={{ position: "absolute", top: 150, bottom: 160, left: 150, right: 150, display: "flex", gap: 40, alignItems: "center" }}>
      <div style={{ flex: 1.55, display: "flex", flexDirection: "column", gap: 18 }}>
        <div style={{ fontFamily: FONTS.black, fontWeight: 900, fontSize: 52, color: COLORS.ink, opacity: qp, textAlign: "center" }}>
          {data.question ?? `${data.a} と ${data.b} を割り切る最大の数は？`}
        </div>
        <div style={{ display: "grid", gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: 8, minHeight: rows * 64 }}>
          {cells.map((n, i) => {
            const hit = data.a % n === 0 && data.b % n === 0;
            const latest = i === cells.length - 1;
            const tone = hit ? TONES.mint : latest ? TONES.sky : TONES.peach;
            return (
              <div key={n} style={{ height: 56, borderRadius: 8, border: `2px solid ${tone.stroke}`, backgroundColor: hit ? tone.bg : latest ? tone.bg : COLORS.white, display: "flex", alignItems: "center", justifyContent: "center", gap: 4, fontFamily: FONTS.mono, fontSize: 24, color: hit ? tone.text : latest ? tone.text : COLORS.muted, opacity: hit || latest ? 1 : 0.75 }}>
                {n}
                <span style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 20, color: hit ? TONES.mint.stroke : TONES.peach.stroke }}>{hit ? "✓" : latest ? "?" : "✕"}</span>
              </div>
            );
          })}
        </div>
      </div>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 16, opacity: frame >= start ? 1 : 0 }}>
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 32, color: COLORS.muted }}>試した候補の数</div>
        <div style={{ fontFamily: FONTS.mono, fontSize: 150, lineHeight: 1, color: done ? TONES.mint.text : TONES.peach.text }}>{tried}</div>
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: COLORS.ink, textAlign: "center", lineHeight: 1.5 }}>
          {data.a} ÷ <span style={{ fontFamily: FONTS.mono }}>{Math.max(current, data.to)}</span>
          <br />
          {data.b} ÷ <span style={{ fontFamily: FONTS.mono }}>{Math.max(current, data.to)}</span>
        </div>
        {done && (
          <div style={{ marginTop: 10, fontFamily: FONTS.black, fontWeight: 900, fontSize: 38, color: TONES.mint.text, backgroundColor: TONES.mint.bg, border: `2.5px solid ${TONES.mint.stroke}`, borderRadius: 12, padding: "10px 28px", transform: `scale(${interpolate(dp, [0, 1], [0.8, 1])})`, opacity: dp, textAlign: "center" }}>
            {total}個目でやっと「{data.to}」
          </div>
        )}
      </div>
    </div>
  );
};

// ---------------- SearchHook ----------------
export interface SearchHookData {
  query: string;
  time: string;
  pages: string;
  pagesAt?: number;
  teaser: { label: string; before: string; after: string; at?: number };
  footer?: { text: string; at?: number };
}

export const SearchHook: React.FC<{ data: SearchHookData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const typed = Math.floor(interpolate(frame, [6, 6 + data.query.length * 3], [0, data.query.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const doneTyping = 6 + data.query.length * 3;
  const resP = spring({ frame: Math.max(0, frame - doneTyping - 6), fps, config: { damping: 14, stiffness: 150 } });
  const pagesStart = atFrame(narration, data.pagesAt ?? 1, 1);
  const pp = interpolate(frame, [pagesStart, pagesStart + 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tStart = atFrame(narration, data.teaser.at ?? 3, 3);
  const tp = spring({ frame: Math.max(0, frame - tStart), fps, config: { damping: 14, stiffness: 140 } });
  const strike = interpolate(frame, [tStart + 30, tStart + 45], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const ap = spring({ frame: Math.max(0, frame - tStart - 40), fps, config: { damping: 10, stiffness: 170 } });
  const fStart = data.footer ? atFrame(narration, data.footer.at ?? 4, 4) : 99999;
  const fp = spring({ frame: Math.max(0, frame - fStart), fps, config: { damping: 15, stiffness: 140 } });
  const cursorOn = Math.floor(frame / 15) % 2 === 0;
  // page grid (stacked docs)
  const docs = 40;
  const shownDocs = Math.round(pp * docs);
  return (
    <div style={{ position: "absolute", top: 110, bottom: 230, left: 130, right: 130, display: "flex", gap: 50, alignItems: "center" }}>
      <div style={{ flex: 1.2, display: "flex", flexDirection: "column", gap: 26 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 18, backgroundColor: COLORS.white, border: `2.5px solid ${COLORS.ink}`, borderRadius: 999, padding: "20px 34px", boxShadow: "0 5px 0 rgba(42,39,36,0.1)" }}>
          <svg width={40} height={40} viewBox="0 0 40 40"><circle cx={17} cy={17} r={11} stroke={COLORS.ink} strokeWidth={3.5} fill="none" /><line x1={25} y1={25} x2={35} y2={35} stroke={COLORS.ink} strokeWidth={4} strokeLinecap="round" /></svg>
          <span style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 44, color: COLORS.ink }}>{data.query.slice(0, typed)}<span style={{ opacity: cursorOn && typed < data.query.length + 1 ? 1 : 0 }}>|</span></span>
        </div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 18, opacity: resP, transform: `translateY(${interpolate(resP, [0, 1], [10, 0])}px)`, paddingLeft: 20 }}>
          <span style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: COLORS.muted }}>検索結果まで</span>
          <span style={{ fontFamily: FONTS.black, fontWeight: 900, fontSize: 96, color: TONES.mint.text }}>{data.time}</span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 24, opacity: pp > 0 ? 1 : 0, paddingLeft: 20 }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(10, 22px)", gap: 6 }}>
            {Array.from({ length: docs }).map((_, i) => (
              <div key={i} style={{ width: 22, height: 28, borderRadius: 3, border: `1.5px solid ${TONES.sky.stroke}`, backgroundColor: i < shownDocs ? TONES.sky.bg : "transparent", opacity: i < shownDocs ? 1 : 0.15 }} />
            ))}
          </div>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 38, color: TONES.sky.text }}>{data.pages}<br /><span style={{ fontSize: 26, color: COLORS.muted }}>から一瞬で選ぶ</span></div>
        </div>
      </div>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 22, opacity: tp, transform: `scale(${interpolate(tp, [0, 1], [0.92, 1])})`, backgroundColor: COLORS.white, border: `2px solid ${COLORS.frameStroke}`, borderRadius: 16, padding: "30px 24px", boxShadow: "0 5px 0 rgba(42,39,36,0.08)" }}>
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: COLORS.muted, textAlign: "center" }}>{data.teaser.label}</div>
        <div style={{ position: "relative", fontFamily: FONTS.black, fontWeight: 900, fontSize: 84, color: TONES.peach.text }}>
          {data.teaser.before}
          <div style={{ position: "absolute", left: -6, right: -6, top: "52%", height: 7, backgroundColor: TONES.peach.stroke, transformOrigin: "left", transform: `scaleX(${strike})` }} />
        </div>
        <div style={{ fontFamily: FONTS.sans, fontSize: 40, color: COLORS.muted, opacity: ap }}>↓</div>
        <div style={{ fontFamily: FONTS.black, fontWeight: 900, fontSize: 120, color: TONES.mint.text, opacity: ap, transform: `scale(${interpolate(ap, [0, 1], [0.7, 1])})` }}>{data.teaser.after}</div>
      </div>
      {data.footer && (
        <div style={{ position: "absolute", bottom: -36, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: fp, transform: `translateY(${interpolate(fp, [0, 1], [12, 0])}px)` }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 34, color: TONES.peach.text, backgroundColor: TONES.peach.bg, border: `2px solid ${TONES.peach.stroke}`, borderRadius: 999, padding: "10px 34px" }}>{data.footer.text}</div>
        </div>
      )}
    </div>
  );
};

// ---------------- NumeralCompare ----------------
export interface NumeralCompareData {
  left: { title: string; lines: string[]; note: string; at?: number; countAt?: number };
  right: { title: string; lines: string[]; note: string; at?: number };
  takeaway?: { text: string; at?: number };
}

export const NumeralCompare: React.FC<{ data: NumeralCompareData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const panel = (side: NumeralCompareData["left"], tone: AccentTone, idx: number, stepLines: boolean) => {
    const start = atFrame(narration, side.at, idx);
    const p = spring({ frame: Math.max(0, frame - start), fps, config: { damping: 15, stiffness: 140 } });
    const t = TONES[tone];
    return (
      <div style={{ flex: 1, backgroundColor: COLORS.white, border: `2.5px solid ${t.stroke}`, borderRadius: 14, overflow: "hidden", opacity: p, transform: `translateY(${interpolate(p, [0, 1], [16, 0])}px)`, boxShadow: "0 5px 0 rgba(42,39,36,0.08)", display: "flex", flexDirection: "column" }}>
        <div style={{ backgroundColor: t.bg, borderBottom: `2px solid ${t.stroke}`, padding: "16px 28px", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 36, color: t.text, textAlign: "center" }}>{side.title}</div>
        <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "18px 0" }}>
          {side.lines.map((l, i) => {
            const lp = stepLines ? interpolate(frame, [start + 10 + i * 9, start + 18 + i * 9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
            if (l === "---") return <div key={i} style={{ width: 230, height: 3, backgroundColor: COLORS.ink, margin: "6px 0", opacity: lp }} />;
            const sc = (side as { countAt?: number }).countAt;
            let hi = false;
            if (sc !== undefined) {
              const cs = atFrame(narration, sc, 0);
              if (frame >= cs) {
                const seq = side.lines.map((x, k) => (x.trim() === "…" ? -1 : k)).filter((k) => k >= 0);
                const step = Math.floor((frame - cs) / 12);
                hi = seq[Math.min(step, seq.length - 1)] === i;
              }
            }
            return <div key={i} style={{ fontFamily: FONTS.mono, fontSize: 56, lineHeight: 1.12, color: hi ? t.text : COLORS.ink, backgroundColor: hi ? t.bg : "transparent", borderRadius: 8, padding: "0 14px", whiteSpace: "pre", opacity: lp }}>{l}</div>;
          })}
        </div>
        <div style={{ borderTop: `1.5px dashed ${t.stroke}`, padding: "14px 20px", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 30, color: t.text, textAlign: "center" }}>{side.note}</div>
      </div>
    );
  };
  const tkStart = data.takeaway ? atFrame(narration, data.takeaway.at, 3) : 99999;
  const tk = spring({ frame: Math.max(0, frame - tkStart), fps, config: { damping: 15, stiffness: 140 } });
  return (
    <div style={{ position: "absolute", top: 120, bottom: 200, left: 200, right: 200, display: "flex", flexDirection: "column", gap: 22 }}>
      <div style={{ flex: 1, display: "flex", gap: 40 }}>
        {panel(data.left, "peach", 0, false)}
        {panel(data.right, "mint", 1, true)}
      </div>
      {data.takeaway && (
        <div style={{ alignSelf: "center", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 32, color: TONES.mint.text, backgroundColor: TONES.mint.bg, border: `2px solid ${TONES.mint.stroke}`, borderRadius: 999, padding: "10px 34px", opacity: tk }}>{data.takeaway.text}</div>
      )}
    </div>
  );
};

// ---------------- ArrayStrip ----------------
export interface ArrayOp {
  type: "access" | "insert" | "scan" | "bisect" | "states";
  states?: { cells: string[]; hi?: number[]; dim?: number[]; done?: number[]; label?: string }[];
  per?: number;
  target?: string;
  stepsAt?: number[];
  index?: number;
  to?: number;
  value?: string;
  at?: number;
}
export interface ArrayStripData {
  title?: string;
  cells: string[];
  startAddress?: number;
  mode?: "array" | "tape";
  ops?: ArrayOp[];
  caption?: string;
  captionAt?: number;
  hideIndex?: boolean;
  vertical?: boolean;
}

export const ArrayStrip: React.FC<{ data: ArrayStripData; narration: NarrationChunk[] }> = ({ data, narration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ops = data.ops ?? [];
  const base = data.startAddress ?? 0;
  // find active op (latest started)
  let active: { op: ArrayOp; start: number } | null = null;
  ops.forEach((op, i) => {
    const st = atFrame(narration, op.at, i + 1);
    if (frame >= st) active = { op, start: st };
  });
  // apply inserts that have started to get current cell list
  let cells = [...data.cells];
  let insertInfo: { index: number; start: number } | null = null;
  ops.forEach((op, i) => {
    const st = atFrame(narration, op.at, i + 1);
    if (op.type === "insert" && frame >= st && op.index !== undefined) {
      cells.splice(op.index, 0, op.value ?? "?");
      insertInfo = { index: op.index, start: st };
    }
  });
  // states op: show a sequence of array states
  let st: { cells: string[]; hi?: number[]; dim?: number[]; done?: number[]; label?: string } | null = null;
  let stStart = 0;
  ops.forEach((op, i) => {
    if (op.type !== "states" || !op.states) return;
    const s0 = atFrame(narration, op.at, i + 1);
    if (frame < s0) return;
    const per = op.per ?? 45;
    const starts = op.states.map((_, k) => {
      if (!op.stepsAt) return s0 + k * per;
      const c = op.stepsAt[Math.min(k, op.stepsAt.length - 1)];
      const dup = op.stepsAt.slice(0, k).filter((x) => x === c).length;
      return atFrame(narration, c, 0) + dup * per;
    });
    const k = Math.max(0, starts.filter((f) => frame >= f).length - 1);
    st = op.states[k];
    stStart = starts[k];
  });
  const stS = st as { cells: string[]; hi?: number[]; dim?: number[]; done?: number[]; label?: string } | null;
  if (stS) cells = [...stS.cells];
  const n = Math.max(cells.length, data.cells.length + ops.filter((o) => o.type === "insert").length);
  const cellW = Math.min(150, Math.floor(1500 / n) - 12);
  const gap = 12;
  const totalW = n * cellW + (n - 1) * gap;
  const x0 = (1920 - totalW) / 2;
  const y0 = 430;
  const enter = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 15, stiffness: 140 } });
  const a = active as { op: ArrayOp; start: number } | null;
  // pointer position
  let ptrIndex = -1;
  let ptrP = 0;
  if (a) {
    const local = frame - a.start;
    if (a.op.type === "access") {
      ptrIndex = a.op.index ?? 0;
      ptrP = spring({ frame: Math.max(0, local), fps, config: { damping: 12, stiffness: 170 } });
    } else if (a.op.type === "scan") {
      const to = a.op.to ?? cells.length - 1;
      ptrIndex = Math.min(to, Math.floor(local / 12));
      ptrP = 1;
    }
  }
  const ins = insertInfo as { index: number; start: number } | null;
  // bisect state
  let bis: { lo: number; hi: number; mid: number; found: boolean; step: number } | null = null;
  if (a && a.op.type === "bisect") {
    const tgt = Number(a.op.target);
    const vals = cells.map(Number);
    let lo = 0, hi = cells.length - 1, k = 0;
    const local = frame - a.start;
    const per = 42;
    let nStep = Math.floor(local / per);
    if (a.op.stepsAt) { nStep = a.op.stepsAt.filter((c) => frame >= atFrame(narration, c, 0)).length - 1; }
    let found = false, mid = Math.floor((lo + hi) / 2);
    for (;;) {
      mid = Math.floor((lo + hi) / 2);
      if (k >= nStep) break;
      if (vals[mid] === tgt) { found = true; break; }
      if (vals[mid] < tgt) lo = mid + 1; else hi = mid - 1;
      k++;
      if (lo > hi) break;
    }
    if (!found && vals[mid] === tgt && (a.op.stepsAt ? k >= a.op.stepsAt.length - 1 : local - k * per > 20)) found = true;
    bis = { lo, hi, mid, found, step: k + 1 };
  }
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      {data.title && <div style={{ position: "absolute", top: 230, left: 0, right: 0, textAlign: "center", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 34, color: COLORS.muted, opacity: enter }}>{data.title}</div>}
      {cells.map((c, i) => {
        let x = x0 + i * (cellW + gap);
        let op = 1;
        let dy = 0;
        let tone = TONES.sky;
        if (ins) {
          const shift = interpolate(frame - ins.start, [0, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          const drop = interpolate(frame - ins.start, [36, 56], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          if (i > ins.index) x = x - (cellW + gap) * (1 - shift); // phase 1: slide right
          if (i === ins.index) { dy = -160 * (1 - drop); op = drop; tone = TONES.mint; } // phase 2: drop in
          if (i > ins.index && shift < 1) tone = TONES.peach;
        }
        if (stS) {
          if (stS.done?.includes(i)) tone = TONES.mint;
          if (stS.hi?.includes(i)) { tone = TONES.peach; dy = -18 * spring({ frame: Math.max(0, frame - stStart), fps, config: { damping: 12, stiffness: 160 } }); }
          if (stS.dim?.includes(i)) op = 0.35;
        }
        const b2 = bis as { lo: number; hi: number; mid: number; found: boolean; step: number } | null;
        const isPtr = i === ptrIndex;
        if (b2) {
          if (i < b2.lo || i > b2.hi) { tone = TONES.neutral; op = 0.35; }
          if (i === b2.mid) tone = b2.found ? TONES.mint : TONES.peach;
        }
        const scanned = a && a.op.type === "scan" && i < ptrIndex;
        if (isPtr) tone = a && a.op.type === "scan" ? TONES.peach : TONES.mint;
        return (
          <React.Fragment key={i + c}>
            <div style={{ position: "absolute", left: data.vertical ? 960 - 210 + (dy !== 0 ? 0 : 0) : x, top: data.vertical ? 640 - i * 100 + dy : y0 + dy - (isPtr && a?.op.type === "access" ? 26 * ptrP : 0), width: data.vertical ? 420 : cellW, height: data.vertical ? 88 : cellW * 0.9, borderRadius: 10, border: `${isPtr ? 3.5 : 2.5}px solid ${tone.stroke}`, backgroundColor: isPtr || (stS && (stS.hi?.includes(i) || stS.done?.includes(i))) || (b2 && (i === b2.mid || i < b2.lo || i > b2.hi)) || (ins && i >= ins.index) ? tone.bg : scanned ? COLORS.neutralBg : COLORS.white, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONTS.sans, fontWeight: 700, fontSize: data.vertical ? 40 : Math.min(54, cellW * 0.42), color: COLORS.ink, opacity: op * enter, boxShadow: "0 4px 0 rgba(42,39,36,0.08)" }}>{c}</div>
            {data.mode !== "tape" && !data.hideIndex && <div style={{ position: "absolute", left: x0 + i * (cellW + gap), width: cellW, top: y0 + cellW * 0.9 + 14, textAlign: "center", fontFamily: FONTS.mono, fontSize: 26, color: COLORS.muted, opacity: enter }}>{base + i}</div>}
          </React.Fragment>
        );
      })}
      {stS && stS.label && <div style={{ position: "absolute", top: y0 - 110, left: 0, right: 0, textAlign: "center", fontFamily: FONTS.sans, fontWeight: 700, fontSize: 32, color: TONES.peach.text }}>{stS.label}</div>}
      {bis && (() => { const b3 = bis as { mid: number; found: boolean; step: number }; return (
        <div style={{ position: "absolute", left: x0 + b3.mid * (cellW + gap) + cellW / 2 - 90, width: 180, top: y0 - 120, textAlign: "center" }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 28, color: b3.found ? TONES.mint.text : TONES.peach.text, whiteSpace: "nowrap" }}>{b3.found ? `${b3.step}回目で発見！` : `${b3.step}回目：真ん中`}</div>
          <div style={{ fontSize: 44, color: b3.found ? TONES.mint.stroke : TONES.peach.stroke, lineHeight: 1 }}>▼</div>
        </div>); })()}
      {ptrIndex >= 0 && (
        <div style={{ position: "absolute", left: x0 + ptrIndex * (cellW + gap) + cellW / 2 - 60, width: 120, top: y0 - 150, textAlign: "center", opacity: ptrP }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 28, color: a?.op.type === "scan" ? TONES.peach.text : TONES.mint.text, whiteSpace: "nowrap" }}>{a?.op.type === "scan" ? `${ptrIndex + 1}つ目` : `${base + ptrIndex}番地`}</div>
          <div style={{ fontSize: 44, color: a?.op.type === "scan" ? TONES.peach.stroke : TONES.mint.stroke, lineHeight: 1 }}>▼</div>
        </div>
      )}
      {data.caption && <div style={{ position: "absolute", top: data.vertical ? 745 : y0 + cellW + 70, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: data.captionAt === undefined ? 1 : spring({ frame: Math.max(0, frame - atFrame(narration, data.captionAt, 0)), fps, config: { damping: 15, stiffness: 140 } }) }}><div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 32, color: COLORS.ink, backgroundColor: COLORS.white, border: `1.5px solid ${COLORS.frameStroke}`, borderRadius: 8, padding: "10px 28px", opacity: enter }}>{data.caption}</div></div>}
    </div>
  );
};
