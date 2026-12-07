import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import annotations from "../../data/annotations.json";

const FONT = "'Noto Sans JP', sans-serif";
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.45), 0 4px 22px rgba(0,0,0,0.35)";
const RED = "#d8322a";
const BLUE = "#2c63d8";
const COLORS: Record<string, string> = { red: RED, blue: BLUE };
const clampOpt = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Line = { id: string; text: string; start: number; end: number; y: number };

const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, y: (n as { y?: number }).y ?? 0.6, start: n.at - 0.05, end: Math.min(n.at + dur + 0.35, next - 0.08) };
});

// 「」で囲んだ語と、赤・青の語に色をつける
const Colored: React.FC<{ text: string }> = ({ text }) => {
  const parts = text.split(/(「[^」]+」|赤|青)/);
  return (
    <>
      {parts.map((p, i) => {
        if (p === "赤") return <span key={i} style={{ color: "#ff6a5c" }}>{p}</span>;
        if (p === "青") return <span key={i} style={{ color: "#7fa8ff" }}>{p}</span>;
        if (p === "「回る」") return <span key={i} style={{ color: "#b9d0ec" }}>{p}</span>;
        if (p.startsWith("「")) return <span key={i} style={{ color: "#ffd75a" }}>{p}</span>;
        return <React.Fragment key={i}>{p}</React.Fragment>;
      })}
    </>
  );
};

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  const long = line.text.split("\n").some((s) => s.length > 15);
  return (
    <div
      style={{
        position: "absolute",
        top: `${line.y * 100}%`,
        left: 50,
        right: 50,
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 700,
        fontSize: long ? 50 : 64,
        lineHeight: 1.38,
        letterSpacing: "0.03em",
        color: "#fff",
        whiteSpace: "pre-line",
        opacity: o,
        transform: `translateY(${rise}px)`,
        textShadow: SHADOW,
      }}
    >
      <Colored text={line.text} />
    </div>
  );
};

type Row = { f: number; p: number[]; a: number[] };
type Label = { from: number; to: number; text: string; color: string; rows: Row[] };

const LabelView: React.FC<{ lb: Label; frame: number }> = ({ lb, frame }) => {
  const { width, height, fps } = useVideoConfig();
  const f = frame + 1;
  const r = lb.rows.find((x) => x.f === f);
  if (!r) return null;
  const f0 = Math.round(lb.from * fps) + 1;
  const f1 = Math.round(lb.to * fps);
  const pop = interpolate(f - f0, [0, 8], [0, 1], { ...clampOpt, easing: Easing.out(Easing.back(1.8)) });
  const fade = Math.min(interpolate(f - f0, [0, 4], [0, 1], clampOpt), interpolate(f1 - f, [0, 6], [0, 1], clampOpt));
  const x = r.p[0] * width;
  const y = r.p[1] * height;
  const col = COLORS[lb.color] ?? "#333";
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%, -100%) scale(${0.6 + 0.4 * pop})`,
        transformOrigin: "50% 100%",
        opacity: fade,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
      }}
    >
      <div
        style={{
          background: col,
          color: "#fff",
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 40,
          padding: "8px 22px 10px",
          borderRadius: 40,
          whiteSpace: "nowrap",
          boxShadow: "0 4px 16px rgba(0,0,0,0.35)",
          border: "3px solid rgba(255,255,255,0.9)",
        }}
      >
        {lb.text}
      </div>
      <div style={{ width: 0, height: 0, borderLeft: "12px solid transparent", borderRight: "12px solid transparent", borderTop: `14px solid rgba(255,255,255,0.9)` }} />
    </div>
  );
};

const Badge: React.FC<{ t: number }> = ({ t }) => {
  const b = edit.badges.find((x) => t >= x.from && t < x.to);
  if (!b) return null;
  const s = interpolate(t - b.from, [0, 0.25], [0, 1], { ...clampOpt, easing: Easing.out(Easing.back(2.0)) });
  const o = Math.min(interpolate(t - b.from, [0, 0.1], [0, 1], clampOpt), interpolate(b.to - t, [0, 0.2], [0, 1], clampOpt));
  return (
    <div style={{ position: "absolute", top: `${b.y * 100}%`, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: o }}>
      <div
        style={{
          transform: `scale(${s})`,
          background: "rgba(255,255,255,0.94)",
          color: "#111",
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 58,
          padding: "10px 34px 14px",
          borderRadius: 18,
          boxShadow: "0 6px 24px rgba(0,0,0,0.35)",
          letterSpacing: "0.04em",
        }}
      >
        <span style={{ color: RED }}>●</span> {b.text}
      </div>
    </div>
  );
};

// 坂を下るエネルギーの分かれ方（進む : 回る）。中身あり 1 : 0.4、中空（厚さ5mm）1 : 0.587
const ROWS = [
  { name: "中身あり", color: RED, move: 1 / 1.4, spin: 0.4 / 1.4 },
  { name: "中が空っぽ", color: BLUE, move: 1 / 1.587, spin: 0.587 / 1.587 },
];

const Energy: React.FC<{ t: number }> = ({ t }) => {
  const en = edit.energy;
  if (t < en.from || t > en.to) return null;
  const o = Math.min(interpolate(t - en.from, [0, 0.3], [0, 1], clampOpt), interpolate(en.to - t, [0, 0.3], [0, 1], clampOpt));
  const fill = interpolate(t, en.fill, [0, 1], { ...clampOpt, easing: Easing.inOut(Easing.cubic) });
  const focus = interpolate(t, [en.focus[0], en.focus[0] + 0.4, en.focus[1], en.focus[1] + 0.3], [0, 1, 1, 0], clampOpt);
  const move = interpolate(t, [en.move[0], en.move[0] + 0.4], [0, 1], clampOpt);
  const W = 640;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: 1365,
        opacity: o,
        background: "rgba(16,16,18,0.62)",
        borderRadius: 26,
        padding: "26px 34px 30px",
        fontFamily: FONT,
        color: "#fff",
        boxShadow: "0 8px 30px rgba(0,0,0,0.3)",
      }}
    >
      <div style={{ display: "flex", fontSize: 30, fontWeight: 700, marginLeft: 230, marginBottom: 10, opacity: 0.9 }}>
        <span style={{ width: W * 0.6 }}>
          <span style={{ display: "inline-block", width: 18, height: 18, borderRadius: 4, background: "#ffd75a", marginRight: 10 }} />
          進む
        </span>
        <span>
          <span style={{ display: "inline-block", width: 18, height: 18, borderRadius: 4, background: "#9ab0c8", marginRight: 10 }} />
          回る
        </span>
      </div>
      {ROWS.map((r, i) => {
        const hi = i === 1 ? focus : 0;
        const mHi = move * (i === 1 ? 1 : 0.6);
        return (
          <div key={r.name} style={{ display: "flex", alignItems: "center", marginTop: i ? 18 : 0 }}>
            <div style={{ width: 230, display: "flex", alignItems: "center", fontSize: 36, fontWeight: 700 }}>
              <span style={{ width: 26, height: 26, borderRadius: 13, background: r.color, marginRight: 12, boxShadow: "0 0 0 3px rgba(255,255,255,0.8)" }} />
              {r.name}
            </div>
            <div style={{ position: "relative", width: W, height: 62, borderRadius: 12, background: "rgba(255,255,255,0.12)", overflow: "hidden" }}>
              <div
                style={{
                  position: "absolute", left: 0, top: 0, bottom: 0, width: W * r.move * fill, background: "#ffd75a",
                  display: "flex", alignItems: "center", justifyContent: "center", color: "#3a2a00", fontWeight: 900, fontSize: 34,
                  boxShadow: mHi ? `inset 0 0 0 ${4 * mHi}px #fff` : undefined,
                }}
              >
                {fill > 0.85 && `${Math.round(r.move * 100)}%`}
              </div>
              <div
                style={{
                  position: "absolute", left: W * r.move * fill, top: 0, bottom: 0, width: W * r.spin * fill,
                  background: hi ? `rgb(${154 + 80 * hi},${176 - 60 * hi},${200 - 110 * hi})` : "#9ab0c8",
                  display: "flex", alignItems: "center", justifyContent: "center", color: "#10202e", fontWeight: 900, fontSize: 34,
                  boxShadow: hi ? `inset 0 0 0 ${4 * hi}px #fff` : undefined,
                }}
              >
                {fill > 0.85 && `${Math.round(r.spin * 100)}%`}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const RollingShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const endFade = interpolate(t, [edit.duration - 0.8, edit.duration], [0, 1], clampOpt);
  const lbs = annotations as unknown as Label[];
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(frame + 1)}.png`)} style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.22) 100%)" }} />
      {lbs.filter((o) => t >= o.from - 0.05 && t < o.to + 0.05).map((o, i) => (
        <LabelView key={i} lb={o} frame={frame} />
      ))}
      <Energy t={t} />
      <Badge t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
