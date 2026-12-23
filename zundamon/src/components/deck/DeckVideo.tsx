import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  Sequence,
  Series,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/fonts";
import { Episode } from "../../episodes";
import { ResolvedSlide } from "../../slides";
import { SE_VOLUME } from "../../theme";
import { ChapterCard, ScreenBody, ScreenLine, ScreenVisual, ShotsBody, ShotsVisual, SplitBody, SplitVisual, TokensBody, TokensVisual } from "./DeckExtras";

// 横型（1920×1080）のスライド図解。
// 中央の白いスライドに「章番号＋見出し」と図解（カード・チップ・棒など）を置き、
// セリフが進むごとに要素を1つずつ足していく。左右下にずんだもんとめたん、下に話者つき字幕。

const sans = "DeckSans";
loadFont({ family: sans, url: staticFile("fonts/NotoSansJP-Bold.ttf"), weight: "700" });
loadFont({ family: sans, url: staticFile("fonts/NotoSansJP-Medium.ttf"), weight: "500" });

export const DECK = {
  bg: "#E8E7EC",
  slide: "#F6F5F8",
  card: "#FFFFFF",
  ink: "#26232E",
  muted: "#7A7585",
  line: "#DCD9E2",
  accent: "#3F7D4E", // ずんだ緑
  accentSoft: "#DCEBDD",
  sub: "#B0407A", // めたん色（2つ目の強調）
  subSoft: "#F4DDE9",
  good: "#3F7D4E",
  bad: "#C2453D",
};

// 横（1920×1080）と縦ショート（1080×1920）で配置を切り替える
let SLIDE = { left: 250, top: 36, width: 1420, height: 830 };
let CAPTION = { left: 250, top: 888, width: 1420, height: 150 };
let FRAME_H = 1080;
let PAD = 64;
let VERTICAL = false;
const setGeometry = (vertical: boolean) => {
  VERTICAL = vertical;
  if (vertical) {
    SLIDE = { left: 30, top: 290, width: 1020, height: 900 };
    CAPTION = { left: 30, top: 1205, width: 880, height: 270 };
    FRAME_H = 1740; // 立ち絵の足元（下の UI にかぶらないよう上げる）
    PAD = 30;
  } else {
    SLIDE = { left: 250, top: 36, width: 1420, height: 830 };
    CAPTION = { left: 250, top: 888, width: 1420, height: 150 };
    FRAME_H = 1080;
    PAD = 64;
  }
};

type Item = { head?: string; big?: string; body?: string; tone?: "good" | "bad" | "accent" | "sub"; mark?: "good" | "bad"; value?: number; note?: string };
type DeckVisual = {
  type: string;
  title?: string;
  lead?: string;
  items?: Item[];
  note?: string;
  big?: string;
  sub?: string;
  unit?: string;
  max?: number;
  image?: string;
};

type Group = { head: ResolvedSlide; first: number };

export const DeckVideo: React.FC<{ episode: Episode; slides: ResolvedSlide[]; vertical?: boolean }> = ({ episode, slides, vertical }) => {
  setGeometry(!!vertical);
  // 各セリフがどの図解に属し、何個目まで見せるか
  const info: { group: Group; reveal: number; prevReveal: number; fresh: boolean; chapterNo: number; chapter: string; newChapter: boolean; screen: ScreenLine }[] = [];
  const { fps } = useVideoConfig();
  let videoAt = 0;
  let focus: [number, number, number, number] | null = null;
  let group: Group | null = null;
  let k = 0;
  let chapterNo = 0;
  let chapter = "";
  slides.forEach((s, i) => {
    const newChapter = !!s.slide.chapter;
    if (s.slide.chapter) {
      chapterNo += 1;
      chapter = s.slide.chapter as string;
    }
    const fresh = !s.slide.keep || !group;
    if (fresh) {
      group = { head: s, first: i };
      k = 0;
    } else {
      k += 1;
    }
    const raw = (s.slide as { reveal?: number }).reveal;
    const prev = info.length && !fresh ? info[info.length - 1].reveal : 0;
    const reveal = raw ?? Math.max(prev, k + 1);
    const sl = s.slide as unknown as { at?: number; videoDur?: number; focus?: [number, number, number, number] | null; marks?: ScreenLine["marks"]; quote?: ScreenLine["quote"]; markDelay?: number };
    const head = (group as Group).head.slide as unknown as { videoDur?: number };
    if (fresh) {
      videoAt = 0;
      focus = null;
    }
    if (sl.at !== undefined) videoAt = sl.at;
    const nextFocus = sl.focus !== undefined ? sl.focus : focus;
    const screen: ScreenLine = { videoAt, videoDur: head.videoDur, focus: nextFocus, prevFocus: focus, marks: sl.marks, quote: sl.quote, markDelay: sl.markDelay, fresh };
    focus = nextFocus;
    videoAt += s.durationInFrames / fps;
    info.push({ group: group as Group, reveal, prevReveal: prev, fresh, chapterNo, chapter, newChapter, screen });
  });

  const totalChapters = chapterNo;
  return (
    <AbsoluteFill style={{ background: DECK.bg, backgroundImage: "radial-gradient(#D6D4DD 1.6px, transparent 1.6px)", backgroundSize: "28px 28px", fontFamily: sans, color: DECK.ink }}>
      <div
        style={{
          position: "absolute",
          ...SLIDE,
          background: DECK.slide,
          borderRadius: 28,
          boxShadow: "0 2px 0 rgba(0,0,0,0.04)",
        }}
      />
      {VERTICAL ? <TopBand text={(episode as unknown as { headline?: string }).headline ?? episode.title} /> : null}
      <Series>
        {slides.map((s, i) => (
          <Series.Sequence key={i} durationInFrames={s.durationInFrames}>
            <SlideBody
              visual={info[i].group.head.slide as unknown as DeckVisual}
              reveal={info[i].reveal}
              prevReveal={info[i].prevReveal}
              fresh={info[i].fresh}
              chapterNo={info[i].chapterNo}
              chapter={info[i].chapter}
              cite={info[i].group.head.slide.cite}
              screen={info[i].screen}
              totalChapters={totalChapters}
            />
            {info[i].newChapter && info[i].chapterNo > 1 ? (
              <ChapterCard no={info[i].chapterNo} title={info[i].chapter} color={DECK.accent} area={SLIDE} />
            ) : null}
            {info[i].fresh && !info[i].newChapter && !s.slide.se && i > 0 ? (
              <Audio src={staticFile("se/slide_in.mp3")} volume={SE_VOLUME * 0.6} />
            ) : null}
            <Sprites episode={episode} resolved={s} />
            <Caption episode={episode} resolved={s} />
            {s.voice ? (
              <Sequence from={s.voiceStart}>
                <Audio src={staticFile(s.voice)} />
              </Sequence>
            ) : null}
            {s.slide.se && episode.sounds?.[s.slide.se] ? (
              <Audio src={staticFile(episode.sounds[s.slide.se].file)} volume={SE_VOLUME} />
            ) : null}
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};

// ---- スライド本体 ----

const useIn = (delay = 0) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping: 200 }, durationInFrames: 14 });
};

const SlideBody: React.FC<{
  visual: DeckVisual;
  reveal: number;
  prevReveal: number;
  fresh: boolean;
  chapterNo: number;
  chapter: string;
  cite?: string;
  screen: ScreenLine;
  totalChapters: number;
}> = ({ visual, reveal, prevReveal, fresh, chapterNo, chapter, cite, screen, totalChapters }) => {
  const enter = useIn();
  const e = fresh ? enter : 1;
  const title = visual.title ?? chapter;
  const isScreen = visual.type === "screen";
  return (
    <div style={{ position: "absolute", ...SLIDE, padding: isScreen ? `30px ${PAD}px` : `48px ${PAD}px` }}>
      <div style={{ position: "absolute", right: 48, top: 40, display: "flex", gap: 10 }}>
        {Array.from({ length: totalChapters }, (_, i) => (
          <div key={i} style={{ width: i + 1 === chapterNo ? 44 : 14, height: 14, borderRadius: 7, background: i + 1 <= chapterNo ? DECK.accent : DECK.line }} />
        ))}
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 20, opacity: e }}>
        {chapterNo > 0 ? (
          <div
            style={{
              background: DECK.accent,
              color: "#fff",
              fontWeight: 700,
              fontSize: 30,
              borderRadius: 10,
              padding: "4px 14px",
              fontVariantNumeric: "tabular-nums",
            }}
          >
            {String(chapterNo).padStart(2, "0")}
          </div>
        ) : null}
        <div style={{ fontWeight: 700, fontSize: VERTICAL ? 60 : isScreen ? 44 : 54 }}>{title}</div>
      </div>
      {visual.lead ? (
        <div style={{ marginTop: 18, fontWeight: 500, fontSize: 30, color: DECK.muted, opacity: e }}>{visual.lead}</div>
      ) : null}
      <div
        style={{
          position: "absolute",
          left: PAD,
          right: PAD,
          top: isScreen ? 112 : visual.lead ? 210 : 170,
          bottom: isScreen ? 34 : 70,
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          opacity: e,
          transform: `translateX(${interpolate(e, [0, 1], [60, 0])}px)`,
        }}
      >
        {isScreen ? (
          <ScreenBody visual={visual as unknown as ScreenVisual} line={screen} box={{ width: SLIDE.width - PAD * 2, height: SLIDE.height - 146 }} />
        ) : visual.type === "split" ? (
          <SplitBody visual={visual as unknown as SplitVisual} fresh={fresh} />
        ) : visual.type === "shots" ? (
          <ShotsBody visual={visual as unknown as ShotsVisual} reveal={reveal} prevReveal={fresh ? 0 : prevReveal} />
        ) : visual.type === "tokens" ? (
          <TokensBody visual={visual as unknown as TokensVisual} reveal={reveal} prevReveal={fresh ? 0 : prevReveal} />
        ) : (
          <Body visual={visual} reveal={reveal} prevReveal={fresh ? 0 : prevReveal} />
        )}
      </div>
      {visual.note || cite ? (
        <div style={{ position: "absolute", left: 64, right: 64, bottom: 26, display: "flex", justifyContent: "space-between", fontWeight: 500, fontSize: 22, color: DECK.muted }}>
          <span>{visual.note ? `※${visual.note}` : ""}</span>
          <span>{cite ? `出典：${cite}` : ""}</span>
        </div>
      ) : null}
    </div>
  );
};

// 新しく出た要素だけふわっと出す
const Reveal: React.FC<{ index: number; reveal: number; prevReveal: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  index,
  reveal,
  prevReveal,
  children,
  style,
}) => {
  const isNew = index >= prevReveal;
  const p = useIn(isNew ? 2 + (index - prevReveal) * 6 : -100);
  if (index >= reveal) return <div style={{ ...style, visibility: "hidden" }}>{children}</div>;
  return (
    <div style={{ ...style, opacity: p, transform: `translateY(${interpolate(p, [0, 1], [18, 0])}px)` }}>{children}</div>
  );
};

const toneColor = (t?: string) =>
  t === "good" ? DECK.good : t === "bad" ? DECK.bad : t === "sub" ? DECK.sub : t === "accent" ? DECK.accent : DECK.ink;
const toneSoft = (t?: string) => (t === "sub" || t === "bad" ? DECK.subSoft : DECK.accentSoft);

const Body: React.FC<{ visual: DeckVisual; reveal: number; prevReveal: number }> = ({ visual, reveal, prevReveal }) => {
  const items = visual.items ?? [];
  switch (visual.type) {
    case "cards":
      return (
        <div style={{ display: "flex", gap: 32, alignItems: "stretch" }}>
          {items.map((it, i) => (
            <Reveal key={i} index={i} reveal={reveal} prevReveal={prevReveal} style={{ flex: 1 }}>
              <div style={{ background: DECK.card, borderRadius: 20, border: `2px solid ${DECK.line}`, padding: "30px 32px", height: "100%", boxSizing: "border-box" }}>
                {it.head ? <div style={{ fontWeight: 700, fontSize: 28, color: DECK.muted }}>{it.head}</div> : null}
                {it.big ? (
                  <div style={{ fontWeight: 700, fontSize: it.big.length > 6 ? 54 : 76, lineHeight: 1.2, marginTop: 14, color: toneColor(it.tone) }}>{it.big}</div>
                ) : null}
                {it.body ? <div style={{ fontWeight: 500, fontSize: 30, lineHeight: 1.5, marginTop: 14, whiteSpace: "pre-line" }}>{it.body}</div> : null}
              </div>
            </Reveal>
          ))}
        </div>
      );
    case "chips":
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: 30 }}>
          {items.map((it, i) => (
            <Reveal key={i} index={i} reveal={reveal} prevReveal={prevReveal}>
              <div style={{ display: "flex", alignItems: "center", gap: 26, background: DECK.card, borderRadius: 18, border: `2px solid ${DECK.line}`, padding: "34px 40px" }}>
                <div style={{ background: toneSoft(it.tone), color: toneColor(it.tone ?? "accent"), fontWeight: 700, fontSize: 40, borderRadius: 999, padding: "8px 30px", whiteSpace: "nowrap" }}>
                  {it.head}
                </div>
                <div style={{ flex: 1, fontWeight: 700, fontSize: 50, lineHeight: 1.35 }}>{it.body}</div>
                {it.mark ? (
                  <div style={{ fontWeight: 700, fontSize: 48, color: it.mark === "good" ? DECK.good : DECK.bad }}>{it.mark === "good" ? "○" : "×"}</div>
                ) : null}
              </div>
            </Reveal>
          ))}
        </div>
      );
    case "bars": {
      const max = visual.max ?? Math.max(...items.map((it) => it.value ?? 0));
      return (
        <div style={{ display: "flex", flexDirection: "column", gap: 34 }}>
          {items.map((it, i) => (
            <Reveal key={i} index={i} reveal={reveal} prevReveal={prevReveal}>
              <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
                <div style={{ width: 300 }}>
                  <div style={{ fontWeight: 700, fontSize: 44 }}>{it.head}</div>
                  {it.note ? <div style={{ fontWeight: 500, fontSize: 22, color: DECK.muted }}>{it.note}</div> : null}
                </div>
                <div style={{ flex: 1, display: "flex", alignItems: "center", gap: 20 }}>
                  <div style={{ height: 56, width: `${Math.max(2, ((it.value ?? 0) / max) * 78)}%`, background: toneColor(it.tone ?? "accent"), borderRadius: 8, opacity: 0.85 }} />
                  <div style={{ fontWeight: 700, fontSize: 40, color: toneColor(it.tone ?? "accent"), whiteSpace: "nowrap" }}>{it.big ?? `${it.value}${visual.unit ?? ""}`}</div>
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      );
    }
    case "steps":
      return (
        <div style={{ display: "flex", alignItems: "stretch", gap: 18 }}>
          {items.map((it, i) => (
            <React.Fragment key={i}>
              {i > 0 ? (
                <Reveal index={i} reveal={reveal} prevReveal={prevReveal} style={{ display: "flex", alignItems: "center" }}>
                  <div style={{ fontWeight: 700, fontSize: 56, color: DECK.muted }}>→</div>
                </Reveal>
              ) : null}
              <Reveal index={i} reveal={reveal} prevReveal={prevReveal} style={{ flex: 1 }}>
                <div style={{ background: DECK.card, borderRadius: 20, border: `2px solid ${DECK.line}`, padding: "30px 28px", height: "100%", boxSizing: "border-box" }}>
                  <div style={{ fontWeight: 700, fontSize: 26, color: DECK.accent }}>STEP {i + 1}</div>
                  <div style={{ fontWeight: 700, fontSize: 52, lineHeight: 1.3, marginTop: 10 }}>{it.head}</div>
                  {it.body ? <div style={{ fontWeight: 500, fontSize: 34, lineHeight: 1.5, marginTop: 12, color: DECK.muted, whiteSpace: "pre-line" }}>{it.body}</div> : null}
                </div>
              </Reveal>
            </React.Fragment>
          ))}
        </div>
      );
    case "compare":
      // 2列（左＝×、右＝○ など）。items[0] と items[1] が列見出し、以降は交互に左右の行
      return (
        <div style={{ display: "flex", gap: 40 }}>
          {[0, 1].map((col) => (
            <div key={col} style={{ flex: 1, background: DECK.card, borderRadius: 20, border: `2px solid ${DECK.line}`, padding: "28px 34px" }}>
              <div style={{ fontWeight: 700, fontSize: 58, color: toneColor(items[col]?.tone), paddingBottom: 16, borderBottom: `2px solid ${DECK.line}` }}>{items[col]?.head}</div>
              {items
                .map((it, i) => ({ it, i }))
                .filter(({ i }) => i >= 2 && i % 2 === col)
                .map(({ it, i }) => (
                  <Reveal key={i} index={Math.floor(i / 2)} reveal={reveal} prevReveal={prevReveal}>
                    <div style={{ fontWeight: 700, fontSize: 44, lineHeight: 1.4, marginTop: 30 }}>・{it.body}</div>
                  </Reveal>
                ))}
            </div>
          ))}
        </div>
      );
    case "statement":
    default:
      return (
        <Punch>
          <div style={{ fontWeight: 700, fontSize: 92, lineHeight: 1.3, whiteSpace: "pre-line" }}>
            <Marked text={visual.big ?? ""} />
          </div>
          {visual.sub ? <div style={{ fontWeight: 500, fontSize: 36, color: DECK.muted, marginTop: 26, whiteSpace: "pre-line" }}>{visual.sub}</div> : null}
          {visual.image ? <Img src={staticFile(`illustrations/${visual.image}`)} style={{ maxHeight: 280, marginTop: 24 }} /> : null}
        </Punch>
      );
  }
};

const TopBand: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 0, top: 40, width: 1080, height: 230, background: "#26232E", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center" }}>
    <div style={{ fontWeight: 700, fontSize: text.length > 22 ? 70 : 80, lineHeight: 1.25, whiteSpace: "pre-line", color: "#FFFFFF" }}>
      {text.split(/(【[^】]+】)/).map((part, i) =>
        part.startsWith("【") ? (
          <span key={i} style={{ color: "#FFD43B" }}>
            {part.slice(1, -1)}
          </span>
        ) : (
          <React.Fragment key={i}>{part}</React.Fragment>
        ),
      )}
    </div>
  </div>
);

const Punch: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - 2, fps, config: { damping: 11, stiffness: 160 } });
  return <div style={{ textAlign: "center", transform: `scale(${interpolate(p, [0, 1], [1.25, 1])})`, opacity: Math.min(1, p * 2) }}>{children}</div>;
};

const Marked: React.FC<{ text: string }> = ({ text }) => (
  <>
    {text.split(/(【[^】]+】)/).map((part, i) =>
      part.startsWith("【") ? (
        <span key={i} style={{ color: DECK.accent }}>
          {part.slice(1, -1)}
        </span>
      ) : (
        <React.Fragment key={i}>{part}</React.Fragment>
      ),
    )}
  </>
);

// ---- 字幕 ----

// 文節っぽい区切り（句読点の後、ひらがな→漢字/カタカナ/英数の境目）でだけ改行させる
const phrases = (text: string): string[] => {
  const out: string[] = [];
  let cur = "";
  const chars = [...text];
  chars.forEach((ch, i) => {
    cur += ch;
    const next = chars[i + 1];
    if (!next) return;
    const isHira = /[\u3041-\u309F]/.test(ch);
    const nextHira = /[\u3041-\u309F]/.test(next);
    const nextPunct = /[、。！？!?…ー）」』]/.test(next);
    if (/[、。！？!?…）」』]/.test(ch) && !nextPunct) { out.push(cur); cur = ""; }
    else if (isHira && !nextHira && !nextPunct && !/[「『（]/.test(ch)) { out.push(cur); cur = ""; }
  });
  if (cur) out.push(cur);
  return out;
};

const Caption: React.FC<{ episode: Episode; resolved: ResolvedSlide }> = ({ episode, resolved }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame - resolved.voiceStart) / fps;
  const chunks = resolved.captions ?? [
    { text: (resolved.slide.speech ?? resolved.slide.text).replace(/\n/g, ""), start: 0, end: 999 },
  ];
  const index = Math.max(0, chunks.findIndex((c, i) => t < c.end || i === chunks.length - 1));
  const chunk = chunks[index];
  const sp = episode.speakers?.[resolved.slide.speaker ?? ""];
  const width = [...chunk.text].reduce((w, ch) => w + (/[\x20-\x7e]/.test(ch) ? 0.55 : 1), 0);
  const size = VERTICAL
    ? [64, 58, 52, 46].find((s) => Math.ceil((width * s) / (CAPTION.width - 80)) <= 3) ?? 46
    : [52, 48, 44, 40].find((s) => Math.ceil((width * s) / (CAPTION.width - 120)) <= 2) ?? 40;
  return (
    <div
      style={{
        position: "absolute",
        ...CAPTION,
        background: "#FFFFFF",
        borderRadius: 22,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        borderTop: `6px solid ${sp?.color ?? DECK.accent}`,
        boxSizing: "border-box",
        padding: VERTICAL ? "0 36px" : "0 60px",
      }}
    >
      <div style={{ fontWeight: 700, fontSize: size, lineHeight: 1.4, textAlign: "center", lineBreak: "strict", wordBreak: "keep-all", overflowWrap: "anywhere", textWrap: "balance" } as React.CSSProperties}>{phrases(chunk.text).map((p, i) => (<React.Fragment key={i}>{p}<wbr /></React.Fragment>))}</div>
    </div>
  );
};

// ---- 立ち絵 ----

const isSpeaking = (resolved: ResolvedSlide, t: number) => {
  if (!resolved.voice) return false;
  const chunks = resolved.captions;
  if (!chunks) return t >= 0;
  return chunks.some((c) => t >= c.start && t < c.end - 0.08);
};

const Sprites: React.FC<{ episode: Episode; resolved: ResolvedSlide }> = ({ episode, resolved }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame - resolved.voiceStart) / fps;
  return (
    <>
      {Object.entries(episode.speakers ?? {}).map(([key, sp]) => {
        const active = resolved.slide.speaker === key;
        const expr = active ? (resolved.slide.expression ?? "normal") : "normal";
        const img = sp.images[expr] ?? sp.images.normal;
        if (!img) return null;
        const talking = active && img.talk && isSpeaking(resolved, t) && Math.floor(frame / 4) % 2 === 0;
        const pop = active ? spring({ frame, fps, config: { damping: 12, stiffness: 180 }, durationInFrames: 12 }) : 1;
        const height = sp.height ?? 560;
        const ef = frame;
        let rot = 0;
        let dy = 0;
        let dx = 0;
        if (active && expr === "happy") dy = -Math.abs(Math.sin((Math.min(ef, 24) / 24) * Math.PI * 2)) * 26;
        if (active && expr === "question") rot = interpolate(ef, [0, 10], [0, sp.side === "left" ? -5 : 5], { extrapolateRight: "clamp" });
        if (active && expr === "alert") dx = ef < 14 ? Math.sin(ef * 1.8) * 10 : 0;
        const breathe = active ? 1 + Math.sin(frame / 14) * 0.006 : 1;
        return (
          <Img
            key={key}
            src={staticFile(talking && img.talk ? img.talk : img.file)}
            style={{
              position: "absolute",
              top: VERTICAL ? CAPTION.top + CAPTION.height + 6 : FRAME_H - height * 0.92,
              [sp.side]: sp.side === "left" ? -10 : -10,
              height,
              transform: `translate(${dx}px, ${interpolate(pop, [0, 1], [10, 0]) + (active ? 0 : 14) + dy}px) rotate(${rot}deg) scale(${breathe})`,
              transformOrigin: "50% 100%",
              filter: active ? undefined : "brightness(0.92) saturate(0.8)",
            }}
          />
        );
      })}
    </>
  );
};
