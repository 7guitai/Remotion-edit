import React from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/fonts";
import "@fontsource/dela-gothic-one/japanese-400.css";
import "@fontsource/dela-gothic-one/latin-400.css";
import script from "./script.json";
import timing from "./timing.json";
import { BODY, C, FPS, HEAD, lin, Mark, Mood, Pill, pop, Robot, shake } from "../parts";
import { Line, Shell, Timed } from "../Shell";

const L = script.lines as Line[];
const T = timing.lines as Timed[];
export const AI95_FRAMES = Math.ceil(timing.total * FPS);
const s = (i: number) => T[i].start;
/** i 行目の、j 番目の息継ぎのあと */
const p = (i: number, j: number) => T[i].start + T[i].pauses[j];

const ALL = JSON.stringify(script) + "0123456789.%×=?？！→正解成功失敗残り台個目脱落やり直しミス確認丸投げ仕事次へ回に１予想平均確率見落としない場合の計算連続めたん完走 ";
const wait = delayRender("fonts");
Promise.all([
  loadFont({ family: "MPLUSRounded1cXB", url: staticFile("fonts/MPLUSRounded1c-ExtraBold.ttf") }),
  document.fonts.load('40px "Dela Gothic One"', ALL),
]).then(() => continueRender(wait));

const Center: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", fontFamily: HEAD, color: C.ink, ...style }}>{children}</AbsoluteFill>
);

/* ---------- 0〜1行目: 問い ---------- */
const Ask: React.FC<{ t: number }> = ({ t }) => {
  const tasks = p(0, 0), q = p(0, 1), guess = s(1) + 1.9;
  const up = lin(t, tasks - 0.15, tasks + 0.15);
  const n = Math.floor(lin(t, tasks + 0.1, tasks + 1.5, 0, 20));
  const roll = Math.floor(t * 24);
  return (
    <AbsoluteFill style={{ fontFamily: HEAD, color: C.ink }}>
      <div style={{ position: "absolute", left: 54 - up * 14, top: 50 - up * 20, transform: `scale(${1 - up * 0.42}) rotate(${Math.sin(t * 5) * 3}deg)`, transformOrigin: "0 0" }}>
        <Robot mood="ok" size={400} blink={t % 2.4 > 2.28} badge="AI" />
      </div>
      <div style={{ position: "absolute", left: 470 - up * 190, top: 96 - up * 54, transform: `scale(${1 - up * 0.36})`, transformOrigin: "0 0", whiteSpace: "nowrap" }}>
        <div style={{ fontSize: 88, lineHeight: 1.1 }}>正解率</div>
        <div style={{ fontSize: 176, lineHeight: 1.15, color: C.blue, transform: `scale(${1 + 0.05 * Math.max(0, Math.sin(t * 6)) * (t < tasks ? 1 : 0)})`, transformOrigin: "0 60%" }}>95%</div>
      </div>
      {/* 95% = 20問中19問正解。最初の1コマ目から動かす */}
      {up < 1 ? (
        <div style={{ position: "absolute", left: 40, top: 512, width: 892, display: "grid", gridTemplateColumns: "repeat(10,1fr)", gap: "8px 12px", opacity: 1 - up }}>
          {[...Array(20)].map((_, i) => {
            const at = (i - 5) * 0.09, x = i === 13;
            return (
              <svg key={i} viewBox="0 0 80 80" style={{ width: "100%", height: 88, overflow: "visible", transform: `scale(${(at < 0 ? 1 : pop(t, at, 8)) * (x ? 1.12 : 1)})` }}>
                {x ? <path d="M16 16L64 64M64 16L16 64" stroke={C.red} strokeWidth={17} strokeLinecap="round" /> : <circle cx={40} cy={40} r={27} fill="none" stroke={C.mint} strokeWidth={14} />}
              </svg>
            );
          })}
        </div>
      ) : null}
      <div style={{ position: "absolute", right: 36, top: 112, fontSize: 90, color: C.red, transform: `scale(${pop(t, tasks + 0.35)})` }}>×20個</div>
      <div style={{ position: "absolute", left: 40, top: 312, width: 892, display: "grid", gridTemplateColumns: "repeat(10,1fr)", gap: 12 }}>
        {[...Array(20)].map((_, i) => (
          <div key={i} style={{ height: 72, borderRadius: 12, border: `5px solid ${C.ink}`, background: C.pale, display: "grid", placeItems: "center", fontSize: 32, transform: `scale(${i < n ? pop(t, tasks + 0.1 + (i / 20) * 1.4) : 0})` }}>{i + 1}</div>
        ))}
      </div>
      {t > q ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 478, textAlign: "center", transform: `scale(${pop(t, q)})` }}>
          <span style={{ fontSize: 56, verticalAlign: "38%", marginRight: 24 }}>ぜんぶ成功</span>
          <span style={{ fontSize: 146, lineHeight: 1.1, color: C.red }}>{t < guess ? "？？" : String((roll * 37) % 90 + 10)}%</span>
        </div>
      ) : null}
      <div style={{ position: "absolute", left: 24, bottom: 8, transform: `scale(${pop(t, guess)}) rotate(-4deg)` }}><Pill bg="#FF5FA8" size={42}>めたん予想 90%</Pill></div>
    </AbsoluteFill>
  );
};

/* ---------- 2〜3行目: 答え ---------- */
const Answer: React.FC<{ t: number }> = ({ t }) => {
  const hit = p(2, 0), half = s(3) + 0.25;
  const k = pop(t, hit, 9);
  const up = lin(t, half - 0.1, half + 0.2);
  const w = lin(t, half + 0.1, half + 0.75);
  return (
    <AbsoluteFill style={{ background: t > hit ? C.red : C.ink, fontFamily: HEAD }}>
      {t > hit ? (
        <svg width={972} height={722} style={{ position: "absolute" }}>
          {[...Array(28)].map((_, i) => {
            const a = (i / 28) * Math.PI * 2 + t * 0.12, b = a + 0.1;
            return <path key={i} d={`M486 330L${486 + 1000 * Math.cos(a)} ${330 + 1000 * Math.sin(a)}L${486 + 1000 * Math.cos(b)} ${330 + 1000 * Math.sin(b)}Z`} fill="#D31F1A" />;
          })}
        </svg>
      ) : <Center style={{ fontSize: 150, color: "#fff" }}><div style={{ transform: `scale(${pop(t, s(2))})` }}>正解は…</div></Center>}
      {t > hit ? (
        <Center style={{ color: "#fff", transform: `translateY(${-90 * up}px)` }}>
          <div style={{ fontSize: 340, lineHeight: 1, WebkitTextStroke: `26px ${C.ink}`, paintOrder: "stroke fill", transform: `scale(${2.2 - 1.2 * Math.min(1.08, k)}) rotate(-4deg)`, opacity: lin(t, hit, hit + 0.06) }}>36%</div>
        </Center>
      ) : null}
      {t > half ? (
        <div style={{ position: "absolute", left: 50, right: 50, bottom: 60, height: 130, border: `7px solid ${C.ink}`, borderRadius: 20, overflow: "hidden", display: "flex", background: "#fff", transform: `scale(${pop(t, half)})`, fontSize: 48 }}>
          <div style={{ width: "36%", background: C.yellow, color: C.ink, display: "grid", placeItems: "center" }}>成功 36</div>
          <div style={{ width: "64%", position: "relative" }}>
            <div style={{ position: "absolute", inset: 0, width: `${w * 100}%`, background: C.ink, color: "#fff", display: "grid", placeItems: "center", whiteSpace: "nowrap", overflow: "hidden" }}>失敗 64</div>
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ---------- 100台のレース ---------- */
// 台ごとの脱落順は固定の乱数。残り台数は 100×0.95^n（やり直しありは 100×0.9975^n）を四捨五入した平均値
const rnd = (seed: number) => {
  let a = seed;
  return () => ((a = (a * 16807) % 2147483647) / 2147483647);
};
const shuffle = (seed: number) => {
  const r = rnd(seed), a = [...Array(100)].map((_, i) => i);
  for (let i = 99; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
};
const deathStep = (keep: number, seed: number) => {
  const d = Array(100).fill(99);
  shuffle(seed).forEach((id, k) => {
    for (let n = 1; n <= 20; n++) if (100 - Math.round(100 * keep ** n) > k) { d[id] = n; break; }
  });
  return d;
};
const DIE_A = deathStep(0.95, 7), DIE_B = deathStep(0.9975, 7);
const RETRY = [...Array(21)].map((_, n) => shuffle(100 + n).slice(0, 5));

/** [時刻, 何個目] の折れ線から、各ステップの時刻を出す */
const stepTimes = (keys: [number, number][]) =>
  [...Array(21)].map((_, n) => {
    for (let i = 1; i < keys.length; i++) {
      const [a, x] = keys[i - 1], [b, y] = keys[i];
      if (n <= y && y > x) return a + ((n - x) / (y - x)) * (b - a);
    }
    return keys[keys.length - 1][0];
  });
const STEP_A = stepTimes([[p(4, 1) + 0.1, 0], [p(5, 0), 5], [p(6, 0), 10], [p(7, 0), 20]]);
const STEP_B = stepTimes([[s(12) + 0.75, 0], [p(13, 0), 20]]);
export const SE_STEPS = { a: STEP_A, b: STEP_B };

const Race: React.FC<{ t: number; mode: "a" | "b" }> = ({ t, mode }) => {
  const st = mode === "a" ? STEP_A : STEP_B, die = mode === "a" ? DIE_A : DIE_B;
  const t0 = mode === "a" ? s(4) : s(12);
  let n = 0;
  while (n < 20 && t >= st[n + 1]) n++;
  const alive = die.filter((d) => d > n).length;
  const bump = 1 + 0.16 * Math.max(0, 1 - (t - st[n]) / 0.18) * (n ? 1 : 0);
  const done = n === 20 && t > st[20] + 0.1;
  const stepLen = n < 20 ? st[n + 1] - st[n] : 0.3;
  return (
    <AbsoluteFill style={{ fontFamily: HEAD, color: C.ink, background: done && mode === "b" ? "#E3FBF0" : "#fff" }}>
      <div style={{ position: "absolute", left: 28, top: 20, display: "flex", alignItems: "center", gap: 18 }}>
        <Pill bg={mode === "a" ? C.red : C.mint} size={40}>{mode === "a" ? "丸投げ" : "確認あり"}</Pill>
        <span style={{ fontSize: 46 }}>{n ? `${n}個目` : "スタート"}</span>
      </div>
      <div style={{ position: "absolute", right: 30, top: 0, whiteSpace: "nowrap", transform: `scale(${bump})`, transformOrigin: "100% 50%" }}>
        <span style={{ fontSize: 40 }}>残り </span>
        <span style={{ fontSize: 96, color: mode === "a" ? C.red : C.mint }}>{alive}</span>
        <span style={{ fontSize: 44 }}>台</span>
      </div>
      <div style={{ position: "absolute", left: 28, right: 28, top: 118, height: 22, borderRadius: 11, border: `4px solid ${C.ink}`, overflow: "hidden", background: C.pale }}>
        <div style={{ height: "100%", width: `${Math.min(20, n + (n < 20 ? lin(t, st[n], st[n + 1]) : 0)) * 5}%`, background: mode === "a" ? C.red : C.mint }} />
      </div>
      {die.map((d, i) => {
        const x = 34 + (i % 10) * 91.5, y = 154 + Math.floor(i / 10) * 53.5;
        const a = pop(t, t0 + (i % 10) * 0.02 + Math.floor(i / 10) * 0.025);
        const dead = d <= n ? t - st[d] : -1;
        // 直前にミスした台は、確認ありなら黄色くなって復帰する
        const retry = mode === "b" && n > 0 && n < 21 && RETRY[n].includes(i) && d > n && t - st[n] < Math.max(0.2, stepLen * 1.6);
        const hop = d > n && t > st[0] && !done ? Math.abs(Math.sin((t - st[0]) * 11 + i)) * 7 : done && d > n ? Math.abs(Math.sin(t * 9 + i)) * 12 : 0;
        const mood: Mood = dead >= 0 ? "miss" : retry ? "retry" : "ok";
        const fall = Math.max(0, dead - 0.18);
        return (
          <React.Fragment key={i}>
            {dead > 0.3 ? <div style={{ position: "absolute", left: x + 29, top: y + 26, width: 14, height: 14, borderRadius: 7, background: "#D8DDE6" }} /> : null}
            {dead < 0.75 ? (
              <div style={{ position: "absolute", left: x + 11, top: y - 3 - hop + fall * fall * 1500, zIndex: dead >= 0 ? 5 : retry ? 4 : 1, transform: `scale(${a * (dead >= 0 ? 1.45 : retry ? 1.35 : 1)}) rotate(${fall * (i % 2 ? 260 : -260)}deg)` }}>
                <Robot mood={mood} size={50} simple blink={(t * 1.3 + i * 0.37) % 3 > 2.86} />
              </div>
            ) : null}
          </React.Fragment>
        );
      })}
      {done ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", zIndex: 9, transform: `scale(${pop(t, st[20] + 0.1, 9)}) rotate(-3deg)` }}>
          <span style={{ display: "inline-block", background: mode === "a" ? C.red : C.mint, color: "#fff", border: `8px solid ${C.ink}`, borderRadius: 24, padding: "10px 44px 18px", fontSize: 96 }}>完走 {alive}台</span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ---------- 8〜9行目: 掛け算の曲線 ---------- */
const Curve: React.FC<{ t: number }> = ({ t }) => {
  const mul = s(9), far = p(9, 1);
  const upto = t < far ? lin(t, mul + 0.1, mul + 1.5, 0, 20) : lin(t, far - 0.05, far + 0.9, 20, 100);
  const X = (n: number) => 110 + n * 8, Y = (v: number) => 610 - v * 380;
  const pts = [...Array(101)].map((_, n) => n).filter((n) => n <= upto).map((n) => `${X(n)},${Y(0.95 ** n)}`);
  if (upto < 100) pts.push(`${X(upto)},${Y(0.95 ** upto)}`);
  if (t < mul - 0.05)
    return (
      <Center>
        <div style={{ display: "flex", alignItems: "center", gap: 40, transform: `scale(${pop(t, s(8))})` }}>
          <Robot mood="ok" size={250} badge="AI" />
          <div style={{ fontSize: 70, lineHeight: 1.15 }}>1回だけなら<div style={{ fontSize: 176, color: C.blue }}>95%</div></div>
        </div>
        <div style={{ fontSize: 100, marginTop: 40, color: C.red, transform: `scale(${pop(t, p(8, 0))}) rotate(-3deg)` }}>なんで？</div>
      </Center>
    );
  return (
    <AbsoluteFill style={{ fontFamily: HEAD, color: C.ink }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 34, textAlign: "center", fontSize: 62, whiteSpace: "nowrap" }}>
            {[0, 1, 2].map((i) => <span key={i} style={{ display: "inline-block", transform: `scale(${pop(t, mul + i * 0.25)})` }}>0.95<span style={{ color: C.red, margin: "0 12px" }}>×</span></span>)}
            <span style={{ display: "inline-block", transform: `scale(${pop(t, mul + 0.8)})` }}>…</span>
      </div>
      <svg width={972} height={722} style={{ position: "absolute", fontFamily: HEAD }}>
        <path d="M110 200V610H930" stroke={C.ink} strokeWidth={8} fill="none" strokeLinecap="round" />
        {[0, 20, 40, 60, 80, 100].map((n) => <text key={n} x={X(n)} y={660} fontSize={34} textAnchor="middle">{n}</text>)}
        <text x={930} y={702} fontSize={30} textAnchor="end">続けた個数</text>
        <text x={96} y={Y(1) + 12} fontSize={30} textAnchor="end">100%</text>
        <text x={96} y={Y(0) + 8} fontSize={30} textAnchor="end">0%</text>
        {upto > 0 ? <polygon points={`${X(0)},${Y(0)} ${pts.join(" ")} ${X(upto)},${Y(0)}`} fill="#FFE1DF" /> : null}
        <polyline points={pts.join(" ")} fill="none" stroke={C.red} strokeWidth={14} strokeLinejoin="round" strokeLinecap="round" />
        <circle cx={X(upto)} cy={Y(0.95 ** upto)} r={17} fill={C.red} stroke={C.ink} strokeWidth={6} />
        {upto >= 20 ? <g transform={`translate(${X(20)},${Y(0.358)}) scale(${pop(t, mul + 1.5)})`}>
          <circle r={15} fill={C.yellow} stroke={C.ink} strokeWidth={6} />
          <text x={26} y={-26} fontSize={58}>20個で36%</text></g> : null}
      </svg>
      <div style={{ position: "absolute", right: 34, top: 270, transform: `scale(${pop(t, far + 0.9, 8)}) rotate(-3deg)`, transformOrigin: "100% 100%" }}><Pill bg={C.red} size={64}>100個で0.6%</Pill></div>
    </AbsoluteFill>
  );
};

/* ---------- 10行目 ---------- */
const Doubt: React.FC<{ t: number }> = ({ t }) => (
  <Center>
    <div style={{ transform: `rotate(${Math.sin(t * 9) * 4}deg) scale(${pop(t, s(10))})` }}><Robot mood="sad" size={300} badge="AI" /></div>
    <div style={{ fontSize: 88, marginTop: 34, transform: `scale(${pop(t, p(10, 0))})` }}>長い仕事は<span style={{ color: C.red }}>ムリ？</span></div>
  </Center>
);

/* ---------- 11行目: 確認の輪 ---------- */
const Flow: React.FC<{ t: number }> = ({ t }) => {
  const a = s(11), b = p(11, 0), c = p(11, 1);
  const Box: React.FC<{ x: number; y: number; at: number; bg: string; fg?: string; children: string; w?: number }> = ({ x, y, at, bg, fg = C.ink, children, w = 250 }) => (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: 140, background: bg, color: fg, border: `7px solid ${C.ink}`, borderRadius: 22, display: "grid", placeItems: "center", fontSize: 60, transform: `scale(${pop(t, at)})`, whiteSpace: "nowrap" }}>{children}</div>
  );
  const arrow = (d: string, at: number, color: string, len = 420) => (
    <path d={d} stroke={color} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - lin(t, at, at + 0.3))} opacity={t > at ? 1 : 0} />
  );
  return (
    <AbsoluteFill style={{ fontFamily: HEAD, color: C.ink }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 44, textAlign: "center", fontSize: 72, transform: `scale(${pop(t, a)})` }}><Mark w={lin(t, a + 0.3, a + 0.8)}>頼み方を変える</Mark></div>
      <svg width={972} height={722} style={{ position: "absolute" }}>
        {arrow("M296 300H350M334 282L352 300L334 318", b + 0.35, C.ink)}
        {arrow("M620 300H674M658 282L676 300L658 318", b + 0.95, C.mint)}
        {arrow("M485 382V492M466 474L485 494L504 474", c + 0.05, C.red)}
        {arrow("M350 572H165V392M146 410L165 390L184 410", c + 0.65, C.red, 700)}
      </svg>
      <Box x={40} y={232} at={a + 0.9} bg={C.pale}>仕事</Box>
      <Box x={362} y={232} at={b + 0.45} bg={C.yellow}>確認</Box>
      <Box x={686} y={232} at={b + 1.0} bg={C.mint} fg="#fff">次へ</Box>
      <Box x={362} y={502} at={c + 0.2} bg={C.red} fg="#fff" w={290}>ミス</Box>
      <div style={{ position: "absolute", left: 150, top: 598, fontSize: 44, color: C.red, transform: `scale(${pop(t, c + 0.7)})`, whiteSpace: "nowrap" }}>やり直し</div>
      <div style={{ position: "absolute", left: 690, top: 516, transform: `scale(${pop(t, c + 0.75, 8)}) rotate(-5deg)` }}><Pill bg={C.ink} color={C.yellow} size={54}>1回だけ</Pill></div>
    </AbsoluteFill>
  );
};

/* ---------- 14行目: 400マスに1つ ---------- */
const One400: React.FC<{ t: number }> = ({ t }) => {
  const at = p(14, 0);
  return (
    <AbsoluteFill style={{ fontFamily: HEAD, color: C.ink }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 26, textAlign: "center", fontSize: 58, whiteSpace: "nowrap" }}>
        <span style={{ display: "inline-block", transform: `scale(${pop(t, s(14))})` }}>ミス 5%</span>
        <span style={{ display: "inline-block", color: C.red, margin: "0 22px", transform: `scale(${pop(t, s(14) + 0.35)})` }}>×</span>
        <span style={{ display: "inline-block", transform: `scale(${pop(t, s(14) + 0.5)})` }}>ミス 5%</span>
      </div>
      {[...Array(400)].map((_, i) => {
        const c = i % 20, r = Math.floor(i / 20), hit = i === 148;
        const k = lin(t, s(14) + 0.5 + (c + r) * 0.02, s(14) + 0.7 + (c + r) * 0.02);
        const big = hit ? 1 + 2.6 * pop(t, at, 7) : 1;
        return <div key={i} style={{ position: "absolute", left: 41 + c * 45, top: 130 + r * 28.6, width: 34, height: 21, borderRadius: 6, background: hit && t > at ? C.red : "#CFE0FF", border: hit && t > at ? `2px solid ${C.ink}` : "none", transform: `scale(${k * big})`, zIndex: hit ? 3 : 1 }} />;
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 440, textAlign: "center", zIndex: 5, transform: `scale(${pop(t, at + 0.15, 9)}) rotate(-3deg)` }}><Pill bg={C.red} size={92} style={{ borderWidth: 8 }}>400回に1回</Pill></div>
    </AbsoluteFill>
  );
};

/* ---------- 15行目: まとめ ---------- */
const Sum: React.FC<{ t: number }> = ({ t }) => {
  const a = s(15), b = p(15, 0), c = p(15, 1);
  const Bar: React.FC<{ x: number; at: number; v: number; color: string; label: string }> = ({ x, at, v, color, label }) => {
    const k = lin(t, at + 0.1, at + 0.65), h = v * 4.3 * (1 - (1 - k) ** 3);
    return (
      <div style={{ position: "absolute", left: x, bottom: 134, width: 340 }}>
        <div style={{ fontSize: 122, lineHeight: 1.15, color, textAlign: "center", opacity: t > at ? 1 : 0 }}>{Math.round(v * k)}%</div>
        <div style={{ height: h, background: color, border: `7px solid ${C.ink}`, borderBottom: "none", borderRadius: "20px 20px 0 0", opacity: t > at ? 1 : 0 }} />
        <div style={{ position: "absolute", top: "100%", left: -40, right: -40, textAlign: "center", fontSize: 54, paddingTop: 16, transform: `scale(${pop(t, at)})`, whiteSpace: "nowrap" }}>{label}</div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{ fontFamily: HEAD, color: C.ink }}>
      <Bar x={90} at={a} v={36} color={C.red} label="丸投げ" />
      <Bar x={540} at={b} v={95} color={C.mint} label="1個ずつ確認" />
      <div style={{ position: "absolute", left: 40, right: 40, bottom: 127, height: 7, background: C.ink }} />
      <div style={{ position: "absolute", left: 40, top: 40, width: 440, fontSize: 70, lineHeight: 1.25, transform: `scale(${pop(t, c)}) rotate(-3deg)`, transformOrigin: "30% 50%" }}><Mark>頼み方</Mark><br /><Mark>しだい！</Mark></div>
    </AbsoluteFill>
  );
};

const CUTS: { from: number; el: (t: number) => React.ReactNode }[] = [
  { from: 0, el: (t) => <Ask t={t} /> },
  { from: s(2), el: (t) => <Answer t={t} /> },
  { from: s(4), el: (t) => <Race t={t} mode="a" /> },
  { from: s(8), el: (t) => <Curve t={t} /> },
  { from: s(10), el: (t) => <Doubt t={t} /> },
  { from: s(11), el: (t) => <Flow t={t} /> },
  { from: s(12), el: (t) => <Race t={t} mode="b" /> },
  { from: s(14), el: (t) => <One400 t={t} /> },
  { from: s(15), el: (t) => <Sum t={t} /> },
];

export const Ai95: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let cur = 0;
  while (cur < L.length - 1 && t >= s(cur + 1) - 0.03) cur++;
  let k = 0;
  while (k < CUTS.length - 1 && t >= CUTS[k + 1].from - 0.02) k++;
  const inT = k ? lin(t, CUTS[k].from - 0.02, CUTS[k].from + 0.16) : 1;
  const e = 1 - (1 - inT) ** 3;
  const dx = shake(t, p(2, 0), 22) + shake(t, STEP_A[20] + 0.1, 14) + shake(t, STEP_B[20] + 0.1, 10) + shake(t, p(9, 1) + 0.9, 12);
  return (
    <Shell tag={script.tag} title1={script.title1} title2={script.title2} lines={L} tms={T} cur={cur} t={t} total={timing.total} dx={dx}>
      {inT < 1 ? <AbsoluteFill style={{ transform: `translateX(${-60 * e}%)` }}>{CUTS[k - 1].el(t)}</AbsoluteFill> : null}
      <AbsoluteFill style={{ transform: `translateX(${(1 - e) * 100}%)`, background: "#fff" }}>{CUTS[k].el(t)}</AbsoluteFill>
      {(k === 2 || k === 6 || k === 8) ? <div style={{ position: "absolute", right: 14, bottom: k === 8 ? 4 : 0, fontFamily: BODY, fontSize: 22, color: "#7A8494", background: "#fff", padding: "0 6px" }}>{k === 2 ? "※平均の台数" : "※ミスに必ず気づける場合の平均"}</div> : null}
    </Shell>
  );
};
