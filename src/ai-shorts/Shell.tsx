import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { BODY, C, HEAD, lin, Mark, pop } from "./parts";

export type Line = { who: "z" | "m"; face: string; text: string; mark: string[] };
export type Timed = { start: number; dur: number; mouth: number[][]; pauses: number[] };

const Caption: React.FC<{ line: Line; tm: Timed; t: number }> = ({ line, tm, t }) => {
  const d = t - tm.start;
  const shown = tm.start === 0 ? line.text.length : Math.max(1, Math.ceil(lin(d, 0, tm.dur * 0.8, 0, line.text.length)));
  const hit = new Set<number>();
  line.mark.forEach((m) => {
    const at = line.text.indexOf(m);
    for (let k = 0; at >= 0 && k < m.length; k++) hit.add(at + k);
  });
  // 句読点・助詞の切れ目で折り返すため、読点ごとに塊にする
  const chunks = line.text.split(/(?<=[、。])/);
  let n = 0;
  const z = line.who === "z";
  return (
    <div style={{ position: "absolute", left: 60, width: 900, top: 1196, transform: `scale(${0.94 + 0.06 * pop(t, tm.start - 0.04)})`, transformOrigin: z ? "80% 100%" : "20% 100%" }}>
      <div style={{ background: "#fff", border: `7px solid ${C.ink}`, borderRadius: 26, boxShadow: `10px 10px 0 ${C.ink}`, minHeight: 176, padding: "20px 26px 22px", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: BODY, fontSize: line.text.length > 32 ? 48 : 53, lineHeight: 1.3, color: C.ink, textAlign: "center", textWrap: "balance" } as React.CSSProperties}>
          {chunks.map((c, ci) => (
            <span key={ci} style={{ display: "inline-block" }}>
              {[...c].map((ch) => {
                const i = n++;
                return (
                  <span key={i} style={{ opacity: i < shown ? 1 : 0, color: hit.has(i) ? C.red : C.ink }}>{ch}</span>
                );
              })}
            </span>
          ))}
        </div>
      </div>
      <svg width={60} height={48} style={{ position: "absolute", bottom: -44, left: z ? 660 : 170 }}>
        <path d="M4 0 L30 42 L56 0" fill="#fff" stroke={C.ink} strokeWidth={7} strokeLinejoin="round" />
        <rect x={8} y={-6} width={44} height={9} fill="#fff" />
      </svg>
    </div>
  );
};

const Chara: React.FC<{ who: "z" | "m"; lines: Line[]; tms: Timed[]; cur: number; t: number }> = ({ who, lines, tms, cur, t }) => {
  const talking = lines[cur].who === who;
  // 黙っている間は、直前に自分が話した顔のまま
  let k = cur;
  while (k >= 0 && lines[k].who !== who) k--;
  const face = k >= 0 ? lines[k].face : "normal";
  const d = t - tms[cur].start;
  const open = talking && tms[cur].mouth.some(([a, b]) => d >= a - 0.02 && d < a + (b - a) * 0.72);
  const dir = who === "z" ? "zundamon-ahiru" : "metan-ahiru";
  const hop = talking ? Math.abs(Math.sin(Math.min(d, 0.42) * 7.48)) * 34 * (d < 0.42 ? 1 : 0) : 0;
  const sway = Math.sin(t * 2.2 + (who === "z" ? 0 : 1.7)) * 1.1;
  const s = talking ? 0.94 + 0.06 * pop(t, tms[cur].start) : 0.94;
  const h = who === "z" ? 720 : 760;
  return (
    <div style={{ position: "absolute", top: 1432 - hop, left: who === "z" ? 545 : 60, height: h, transformOrigin: "50% 100%", transform: `scale(${s}) rotate(${sway}deg)`, filter: talking ? "none" : "brightness(.76) saturate(.85)" }}>
      {["", "_talk"].map((m) => (
        <Img key={m} src={staticFile(`characters/${dir}/${face}${m}.png`)} style={{ height: h, position: m ? "absolute" : "static", left: 0, top: 0, opacity: (m === "_talk") === open ? 1 : 0 }} />
      ))}
    </div>
  );
};

export const Shell: React.FC<{
  tag: string; title1: string; title2: string; lines: Line[]; tms: Timed[]; cur: number; t: number; total: number; children: React.ReactNode; dx?: number;
}> = ({ tag, title1, title2, lines, tms, cur, t, total, children, dx = 0 }) => (
  <AbsoluteFill style={{ background: C.yellow, overflow: "hidden" }}>
    <AbsoluteFill style={{ backgroundImage: `linear-gradient(${C.grid} 3px,transparent 3px),linear-gradient(90deg,${C.grid} 3px,transparent 3px)`, backgroundSize: "60px 60px", backgroundPosition: `${(t * 14) % 60}px ${(t * 14) % 60}px`, opacity: 0.55 }} />
    <div style={{ position: "absolute", left: 0, top: 0, height: 14, width: `${(t / total) * 100}%`, background: C.red }} />
    <AbsoluteFill style={{ transform: `translate(${dx}px,${dx * 0.5}px)` }}>
      <div style={{ position: "absolute", left: 40, right: 40, top: 92, height: 292, background: C.ink, borderRadius: 26, textAlign: "center", fontFamily: HEAD, color: "#fff", paddingTop: 52 }}>
        <div style={{ fontSize: 74, lineHeight: 1.24 }}>{title1}</div>
        <div style={{ fontSize: 88, lineHeight: 1.24, color: C.yellow }}>{title2}</div>
        <div style={{ position: "absolute", top: -34, left: 34, background: C.red, border: `6px solid ${C.ink}`, borderRadius: 14, fontSize: 38, padding: "6px 22px 8px" }}>{tag}</div>
      </div>
      <div style={{ position: "absolute", left: 40, top: 416, width: 986, height: 736, background: "#fff", border: `7px solid ${C.ink}`, borderRadius: 26, boxShadow: `12px 12px 0 ${C.ink}`, overflow: "hidden" }}>{children}</div>
      {(["m", "z"] as const).map((w) => <Chara key={w} who={w} lines={lines} tms={tms} cur={cur} t={t} />)}
      <Caption line={lines[cur]} tm={tms[cur]} t={t} />
    </AbsoluteFill>
  </AbsoluteFill>
);

export { Mark };
