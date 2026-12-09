import "@fontsource/noto-sans-jp/500.css";
import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import edit from "../../edit.json";
import script from "../../script.json";
import durations from "../../audio/voice/durations.json";
import ov from "../../data/overlay.json";

const FONT = "'Noto Sans JP', sans-serif";
const W = 1080, H = 1920;
const pad = (n: number) => String(n).padStart(4, "0");
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd21f";
const RED = "#ff5a4f";
const BLUE = "#4fb3ff";
const GREEN = "#5ee36a";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = { ...clamp, easing: Easing.out(Easing.cubic) };

type Shot = { id: string; start: number; end: number; kind?: string; speed?: number; still?: number };
const SHOTS = edit.shots as Shot[];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.start && t < s.end) ?? SHOTS[SHOTS.length - 1];

type Line = { id: string; text: string; start: number; end: number };
const LINES: Line[] = edit.narration.map((n, i) => {
  const line = script.lines.find((l) => l.id === n.id)!;
  const dur = (durations as Record<string, number>)[n.id];
  const next = edit.narration[i + 1]?.at ?? Infinity;
  return { id: n.id, text: line.text, start: n.at - 0.05, end: Math.min(n.at + dur + 0.5, next - 0.08) };
});

const fade = (t: number, a: number, b: number, d = 0.25) =>
  Math.min(interpolate(t, [a, a + d], [0, 1], clamp), interpolate(t, [b - d, b], [1, 0], clamp));

const Panel: React.FC<{ style?: React.CSSProperties; children: React.ReactNode; border?: string }> = ({ style, children, border }) => (
  <div style={{ position: "absolute", padding: "18px 26px 22px", borderRadius: 28, background: "rgba(8,9,12,0.78)",
    border: `2px solid ${border ?? "rgba(255,255,255,0.18)"}`, fontFamily: FONT, color: "#fff", boxShadow: "0 10px 40px rgba(0,0,0,0.45)", ...style }}>
    {children}
  </div>
);

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const line = LINES.find((l) => t >= l.start && t < l.end);
  if (!line) return null;
  const fadeIn = interpolate(t - line.start, [0, 0.14], [0, 1], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(line.end - t, [0, 0.12], [0, 1], { extrapolateRight: "clamp" });
  const o = Math.min(fadeIn, fadeOut);
  const rise = interpolate(fadeIn, [0, 1], [10, 0], { easing: Easing.out(Easing.cubic) });
  const big = line.id === "n07";
  return (
    <div style={{ position: "absolute", top: big ? "40%" : "11%", left: 36, right: 36, textAlign: "center", fontFamily: FONT,
      fontWeight: big ? 900 : 700, fontSize: big ? 130 : 56, lineHeight: 1.4, letterSpacing: "0.02em", color: big ? YELLOW : "#fff",
      whiteSpace: "pre-line", opacity: o, transform: `translateY(${rise}px) scale(${big ? 0.9 + 0.1 * fadeIn : 1})`, textShadow: SHADOW }}>
      {line.text}
    </div>
  );
};

// ---------------------------------------------------------------- B: たたいた音のスペクトル
const Spectrum: React.FC<{ t: number }> = ({ t }) => {
  const a = edit.tap + 0.15, b = 10.05;
  if (t < a || t > b) return null;
  const o = fade(t, a, b);
  const draw = interpolate(t, [a, a + 0.8], [0, 1], ease);
  const decay = Math.exp(-(t - edit.tap) / 2.2);
  const w = 860, h = 300;
  const x = (hz: number) => (hz / 2400) * w;
  const peaks = [[520, 1.0, 14], [1390, 0.28, 18], [2580, 0.12, 22]];
  const pts: string[] = [];
  for (let i = 0; i <= 240; i++) {
    const hz = (i / 240) * 2400;
    let v = 0.02 + 0.015 * Math.sin(i * 1.7) ** 2;
    for (const [c, amp, wid] of peaks) v += amp * Math.exp(-(((hz - c) / wid) ** 2));
    pts.push(`${x(hz)},${h - v * (h - 30) * (0.35 + 0.65 * decay)}`);
  }
  const shown = Math.floor(pts.length * draw);
  return (
    <Panel style={{ left: 60, right: 60, top: 1260, opacity: o }}>
      <div style={{ fontSize: 34, fontWeight: 700, marginBottom: 6 }}>たたいた音の高さ（周波数）</div>
      <svg width={w} height={h + 50}>
        <line x1={0} y1={h} x2={w} y2={h} stroke="rgba(255,255,255,0.4)" strokeWidth={2} />
        {[0, 500, 1000, 1500, 2000].map((hz) => (
          <g key={hz}>
            <line x1={x(hz)} y1={h} x2={x(hz)} y2={h + 8} stroke="rgba(255,255,255,0.5)" strokeWidth={2} />
            <text x={x(hz)} y={h + 36} fill="rgba(255,255,255,0.75)" fontSize={24} textAnchor="middle" fontFamily={FONT}>{hz}</text>
          </g>
        ))}
        <text x={w} y={h + 36} fill="rgba(255,255,255,0.75)" fontSize={22} textAnchor="end" fontFamily={FONT}>Hz</text>
        <polyline points={pts.slice(0, shown).join(" ")} fill="none" stroke={BLUE} strokeWidth={4} />
        {draw > 0.4 && (
          <g opacity={interpolate(t, [a + 0.5, a + 0.9], [0, 1], clamp)}>
            <line x1={x(520)} y1={14} x2={x(520)} y2={h} stroke={YELLOW} strokeWidth={3} strokeDasharray="8 8" />
            <rect x={x(520) + 14} y={8} width={210} height={64} rx={14} fill={YELLOW} />
            <text x={x(520) + 119} y={52} fill="#111" fontSize={40} fontWeight={900} textAnchor="middle" fontFamily={FONT}>520 Hz</text>
          </g>
        )}
      </svg>
    </Panel>
  );
};

// ---------------------------------------------------------------- C/D: スピーカーとグラスの揺れのメーター
const Meter: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const a = 10.3, b = edit.break + 0.05;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.2);
  const hz = ov.hz[frame], db = ov.db[frame], amp = Math.min(ov.amp[frame], 1.02);
  const match = hz === edit.f0;
  const col = hz ? (match ? YELLOW : BLUE) : "rgba(255,255,255,0.4)";
  const danger = amp > 0.75;
  const barH = 520;
  return (
    <>
      <Panel style={{ left: 40, top: 1240, width: 470, opacity: o }} border={hz ? col : undefined}>
        <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.9 }}>🔊 スピーカーの音</div>
        <div style={{ fontSize: 96, fontWeight: 900, lineHeight: 1.05, color: col, fontVariantNumeric: "tabular-nums" }}>
          {hz ? hz : "---"}<span style={{ fontSize: 44, marginLeft: 8 }}>Hz</span>
        </div>
        <div style={{ fontSize: 34, fontWeight: 700, marginTop: 4, fontVariantNumeric: "tabular-nums" }}>
          音の大きさ {db ? `${db.toFixed(0)} dB` : "—"}
        </div>
        <div style={{ fontSize: 26, fontWeight: 700, marginTop: 8, color: match ? YELLOW : "rgba(255,255,255,0.7)" }}>
          {match ? "グラスの音の高さとぴったり" : hz ? "グラスの音の高さ（520Hz）とちがう" : ""}
        </div>
      </Panel>
      <Panel style={{ right: 40, top: 1000, width: 250, height: barH + 190, opacity: o }} border={danger ? RED : undefined}>
        <div style={{ fontSize: 28, fontWeight: 700, textAlign: "center" }}>グラスの揺れ</div>
        <div style={{ position: "relative", margin: "18px auto 0", width: 90, height: barH, borderRadius: 18, background: "rgba(255,255,255,0.12)", overflow: "hidden" }}>
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: `${Math.max(amp * 100, amp > 0 ? 0.8 : 0)}%`,
            background: `linear-gradient(0deg, ${BLUE}, ${amp > 0.5 ? YELLOW : BLUE}, ${amp > 0.8 ? RED : YELLOW})`, borderRadius: 18 }} />
        </div>
        <div style={{ position: "absolute", left: 20, right: 20, top: 18 + 34 + 18, borderTop: `4px dashed ${RED}` }} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 18 + 34 + 26, textAlign: "center", fontSize: 24, fontWeight: 900, color: RED }}>割れる限界</div>
        <div style={{ fontSize: 30, fontWeight: 900, textAlign: "center", marginTop: 14, fontVariantNumeric: "tabular-nums", color: danger ? RED : "#fff" }}>
          {(amp * 100).toFixed(amp < 0.1 ? 1 : 0)}%
        </div>
      </Panel>
      {t > 17.0 && (
        <div style={{ position: "absolute", left: 40, top: 1180, opacity: fade(t, 17.0, b, 0.3), fontFamily: FONT, fontSize: 26, fontWeight: 700,
          color: "rgba(255,255,255,0.85)", textShadow: SHADOW }}>※ ストロボで撮影・揺れは20倍に拡大</div>
      )}
    </>
  );
};

const Badge: React.FC<{ t: number }> = ({ t }) => {
  const s = shotAt(t);
  if (s.kind !== "slow") return null;
  return (
    <div style={{ position: "absolute", left: 36, top: 450, opacity: fade(t, s.start, s.end, 0.15), fontFamily: FONT }}>
      <div style={{ padding: "8px 22px 10px", borderRadius: 18, background: "rgba(10,12,16,0.62)", border: "2px solid rgba(255,255,255,0.22)",
        color: YELLOW, fontWeight: 900, fontSize: 36 }}>▶ スロー 1/12</div>
    </div>
  );
};

// ---------------------------------------------------------------- G: ブランコと共振のグラフ
const Why: React.FC<{ t: number }> = ({ t }) => {
  const a = 32.6, b = 40.75;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  // ブランコ: 押すタイミングが合うと、ふれ幅がだんだん大きく
  const ts = t - a;
  const amp = Math.min(1, 0.15 + ts * 0.14);
  const ang = amp * 0.75 * Math.sin(2 * Math.PI * 0.75 * ts);
  const push = Math.sin(2 * Math.PI * 0.75 * ts) < -0.85;
  const px = 540, py = 470, L = 260;
  const sx = px + L * Math.sin(ang), sy = py + L * Math.cos(ang);
  // グラフ
  const gw = 860, gh = 330;
  const fx = (hz: number) => ((hz - 300) / 400) * gw;
  const peakDraw = interpolate(t, [a + 4.6, a + 6.2], [0, 1], ease);
  const curve: string[] = [];
  for (let i = 0; i <= 400; i++) {
    const hz = 300 + i;
    const r = hz / 520;
    const q = 600;
    const H_ = 1 / Math.sqrt((1 - r * r) ** 2 + (r / q) ** 2);
    const v = Math.min(H_ / 600, 1);
    curve.push(`${fx(hz)},${gh - 10 - v * (gh - 40) * peakDraw}`);
  }
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.55)" }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={px - 160} y1={py} x2={px + 160} y2={py} stroke="#ccc" strokeWidth={10} strokeLinecap="round" />
        <line x1={px} y1={py} x2={sx} y2={sy} stroke="#ddd" strokeWidth={5} />
        <rect x={sx - 50} y={sy - 8} width={100} height={22} rx={8} fill={YELLOW} />
        <circle cx={sx} cy={sy - 40} r={26} fill="#fff" />
        {push && (
          <g>
            <line x1={sx - 150} y1={sy} x2={sx - 70} y2={sy} stroke={RED} strokeWidth={12} strokeLinecap="round" />
            <polygon points={`${sx - 56},${sy} ${sx - 84},${sy - 18} ${sx - 84},${sy + 18}`} fill={RED} />
            <text x={sx - 110} y={sy - 30} fill={RED} fontSize={34} fontWeight={900} textAnchor="middle" fontFamily={FONT}>押す</text>
          </g>
        )}
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 800, textAlign: "center", fontFamily: FONT, fontSize: 34, fontWeight: 700, color: "rgba(255,255,255,0.9)" }}>
        ゆれる速さに合わせて押すと、ふれ幅が積み重なる
      </div>
      <Panel style={{ left: 60, right: 60, top: 1180, opacity: interpolate(t, [a + 4.4, a + 5.0], [0, 1], clamp) }}>
        <div style={{ fontSize: 32, fontWeight: 700, marginBottom: 6 }}>スピーカーの音の高さ と グラスの揺れ</div>
        <svg width={gw} height={gh + 50}>
          <line x1={0} y1={gh - 10} x2={gw} y2={gh - 10} stroke="rgba(255,255,255,0.4)" strokeWidth={2} />
          {[300, 400, 500, 600, 700].map((hz) => (
            <text key={hz} x={fx(hz)} y={gh + 26} fill="rgba(255,255,255,0.75)" fontSize={24} textAnchor="middle" fontFamily={FONT}>{hz}</text>
          ))}
          <text x={gw} y={gh + 48} fill="rgba(255,255,255,0.75)" fontSize={22} textAnchor="end" fontFamily={FONT}>Hz</text>
          <polyline points={curve.join(" ")} fill="none" stroke={YELLOW} strokeWidth={4} />
          <circle cx={fx(400)} cy={gh - 10 - (gh - 40) * peakDraw * (1 / Math.abs(1 - (400 / 520) ** 2)) / 600} r={9} fill={BLUE} />
          <text x={fx(400)} y={gh - 40} fill={BLUE} fontSize={30} fontWeight={900} textAnchor="middle" fontFamily={FONT}>400Hz：揺れ ×1</text>
          {peakDraw > 0.9 && <text x={fx(520) + 16} y={52} fill={YELLOW} fontSize={34} fontWeight={900} fontFamily={FONT}>520Hz：揺れ ×245</text>}
        </svg>
      </Panel>
    </div>
  );
};

// ---------------------------------------------------------------- H: 共振が使われているところ
const UseTitle: React.FC<{ t: number }> = ({ t }) => {
  const a = 40.9, b = 44.2;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const items = [["⌚", "時計"], ["📻", "ラジオ"], ["🌉", "橋"]];
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ display: "flex", justifyContent: "center", gap: 60 }}>
        {items.map(([ic, lb], i) => {
          const g = interpolate(t, [a + 0.3 + i * 0.35, a + 0.7 + i * 0.35], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.8)) });
          return (
            <div key={lb} style={{ transform: `scale(${g})`, opacity: g }}>
              <div style={{ fontSize: 150 }}>{ic}</div>
              <div style={{ fontSize: 46, fontWeight: 900 }}>{lb}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const Quartz: React.FC<{ t: number }> = ({ t }) => {
  const a = 44.3, b = 51.6;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const ts = t - a;
  const vib = Math.sin(ts * 2 * Math.PI * 9) * 6 * interpolate(ts, [0.4, 0.8], [0, 1], clamp);
  const sec = Math.floor(ts);
  const halv = Math.min(15, Math.floor(interpolate(ts, [3.2, 6.4], [0, 15], clamp)));
  const val = 32768 / 2 ** halv;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontSize: 54, fontWeight: 900 }}>
        <span style={{ color: YELLOW }}>①</span> クォーツ時計
      </div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {/* 時計 */}
        <circle cx={330} cy={1000} r={190} fill="rgba(255,255,255,0.06)" stroke="#ddd" strokeWidth={8} />
        {Array.from({ length: 12 }, (_, i) => {
          const an = (i / 12) * 2 * Math.PI;
          return <line key={i} x1={330 + 160 * Math.sin(an)} y1={1000 - 160 * Math.cos(an)} x2={330 + 178 * Math.sin(an)} y2={1000 - 178 * Math.cos(an)} stroke="#ddd" strokeWidth={6} />;
        })}
        <line x1={330} y1={1000} x2={330 + 150 * Math.sin((sec / 60) * 2 * Math.PI + 0.5)} y2={1000 - 150 * Math.cos((sec / 60) * 2 * Math.PI + 0.5)} stroke={RED} strokeWidth={6} strokeLinecap="round" />
        <circle cx={330} cy={1000} r={12} fill={RED} />
        {/* 水晶（音叉の形） */}
        <g transform="translate(760, 900)">
          <rect x={-60} y={120} width={120} height={70} rx={10} fill="#9fc8e8" opacity={0.9} />
          <rect x={-55 - vib} y={-60} width={40} height={190} rx={14} fill="#bfe2ff" />
          <rect x={15 + vib} y={-60} width={40} height={190} rx={14} fill="#bfe2ff" />
          <text x={0} y={250} fill="#cfe7ff" fontSize={34} fontWeight={900} textAnchor="middle" fontFamily={FONT}>水晶</text>
        </g>
      </svg>
      <Panel style={{ left: 60, right: 60, top: 1280 }} border={YELLOW}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>水晶が共振する回数</div>
        <div style={{ fontSize: 92, fontWeight: 900, color: YELLOW, fontVariantNumeric: "tabular-nums", lineHeight: 1.1 }}>
          {Math.round(val).toLocaleString()}<span style={{ fontSize: 44 }}> 回/秒</span>
        </div>
        <div style={{ fontSize: 34, fontWeight: 700, opacity: interpolate(ts, [3.0, 3.4], [0, 1], clamp) }}>
          2で{halv}回わる{halv === 15 ? " → ちょうど1秒に1回、針を進める" : "…"}
        </div>
      </Panel>
    </div>
  );
};

const Radio: React.FC<{ t: number }> = ({ t }) => {
  const a = 51.7, b = 56.5;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const ts = t - a;
  const st = [[594, 0.8], [693, 0.6], [954, 0.9], [1134, 0.7], [1242, 0.75]];
  const gw = 900, x0 = 90;
  const fx = (k: number) => x0 + ((k - 500) / 850) * gw;
  const tune = interpolate(ts, [0.4, 2.6], [620, 954], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const locked = ts > 2.6;
  const bell: string[] = [];
  for (let i = 0; i <= 200; i++) {
    const k = 500 + (i / 200) * 850;
    const v = 1 / (1 + ((k - tune) / 22) ** 2);
    bell.push(`${fx(k)},${1150 - v * 300}`);
  }
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontSize: 54, fontWeight: 900 }}>
        <span style={{ color: YELLOW }}>②</span> ラジオ
      </div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={x0 - 20} y1={1150} x2={x0 + gw} y2={1150} stroke="rgba(255,255,255,0.5)" strokeWidth={3} />
        {st.map(([k, h]) => {
          const on = locked && k === 954;
          return (
            <g key={k}>
              <rect x={fx(k) - 14} y={1150 - h * 200} width={28} height={h * 200} rx={6} fill={on ? YELLOW : "rgba(255,255,255,0.35)"} />
              <text x={fx(k)} y={1192} fill="rgba(255,255,255,0.75)" fontSize={24} textAnchor="middle" fontFamily={FONT}>{k}</text>
            </g>
          );
        })}
        <polyline points={bell.join(" ")} fill="none" stroke={BLUE} strokeWidth={5} />
        <text x={x0 + gw} y={1225} fill="rgba(255,255,255,0.7)" fontSize={22} textAnchor="end" fontFamily={FONT}>kHz（電波の周波数）</text>
        {locked && <text x={fx(954)} y={820} fill={YELLOW} fontSize={80} textAnchor="middle">♪</text>}
      </svg>
      <Panel style={{ left: 60, right: 60, top: 1290 }} border={BLUE}>
        <div style={{ fontSize: 36, fontWeight: 900 }}><span style={{ color: BLUE }}>青</span>：回路がいちばんよく共振する周波数</div>
        <div style={{ fontSize: 32, fontWeight: 700, marginTop: 6, opacity: 0.9 }}>ダイヤルを回して、聞きたい局の周波数に合わせると、その局の電波だけが大きくなる</div>
      </Panel>
    </div>
  );
};

const Bridge: React.FC<{ t: number }> = ({ t }) => {
  const a = 56.6, b = 63.75;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.3);
  const ts = t - a;
  const sway = Math.sin(2 * Math.PI * 0.9 * ts) * Math.min(1, 0.1 + ts * 0.22) * 34;
  const people = Array.from({ length: 26 }, (_, i) => i);
  const deck = (x: number) => 1000 + sway * Math.sin(((x - 90) / 900) * Math.PI);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o, fontFamily: FONT, color: "#fff" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontSize: 54, fontWeight: 900 }}>
        <span style={{ color: RED }}>③</span> こわい共振：橋
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 720, textAlign: "center", fontSize: 32, fontWeight: 700, opacity: 0.85 }}>
        2000年 ロンドン「ミレニアム・ブリッジ」（上から見た図）
      </div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <rect x={40} y={940} width={50} height={120} fill="#555" />
        <rect x={990} y={940} width={50} height={120} fill="#555" />
        <path d={`M 90 ${deck(90) - 40} ${Array.from({ length: 31 }, (_, i) => { const x = 90 + i * 30; return `L ${x} ${deck(x) - 40}`; }).join(" ")} L 990 ${deck(990) + 40} ${Array.from({ length: 31 }, (_, i) => { const x = 990 - i * 30; return `L ${x} ${deck(x) + 40}`; }).join(" ")} Z`}
          fill="rgba(200,210,220,0.25)" stroke="#cfd8e0" strokeWidth={4} />
        {people.map((i) => {
          const x = 120 + ((i * 37 + ts * 60 * (i % 2 ? 1 : -1)) % 840 + 840) % 840;
          const lane = (i % 3) - 1;
          const step = Math.sin(2 * Math.PI * 0.9 * ts + (ts > 2.5 ? 0 : i)) * 6;
          return <circle key={i} cx={x} cy={deck(x) + lane * 22 + step} r={9} fill={i % 2 ? YELLOW : "#fff"} />;
        })}
        <text x={540} y={1120} fill={RED} fontSize={34} fontWeight={900} textAnchor="middle" fontFamily={FONT} opacity={interpolate(ts, [2.4, 2.8], [0, 1], clamp)}>
          ← 横ゆれと、人の歩くリズムがそろう →
        </text>
      </svg>
      <Panel style={{ left: 60, right: 60, top: 1250 }} border={RED}>
        <div style={{ fontSize: 40, fontWeight: 900, color: RED }}>開通から、たった2日で閉鎖</div>
        <div style={{ fontSize: 32, fontWeight: 700, marginTop: 8, opacity: interpolate(ts, [4.2, 4.6], [0, 1], clamp) }}>
          揺れを吸いとる装置（ダンパー）をつけて、2002年に再開。高いビルにも、揺れを打ち消す工夫がされています。
        </div>
      </Panel>
    </div>
  );
};

const End: React.FC<{ t: number }> = ({ t }) => {
  const a = 64.0, b = 69.6;
  if (t < a || t > b) return null;
  const o = fade(t, a, b, 0.4);
  const chips = [["時計", GREEN], ["ラジオ", GREEN], ["楽器", GREEN], ["MRI", GREEN], ["橋・ビルの揺れ対策", RED]];
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: 1330, opacity: o, display: "flex", flexWrap: "wrap", gap: 16, justifyContent: "center", fontFamily: FONT }}>
      {chips.map(([c, col], i) => {
        const g = interpolate(t, [a + 0.4 + i * 0.25, a + 0.8 + i * 0.25], [0, 1], ease);
        return (
          <div key={c} style={{ opacity: g, transform: `translateY(${(1 - g) * 16}px)`, padding: "10px 26px 12px", borderRadius: 999, background: "rgba(8,9,12,0.75)",
            border: `3px solid ${col}`, color: "#fff", fontSize: 40, fontWeight: 900 }}>{c}</div>
        );
      })}
    </div>
  );
};

export const ResonanceShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const s = shotAt(t);
  const endFade = interpolate(t, [edit.duration - 0.6, edit.duration], [0, 1], clamp);
  const still = s.still;
  const bgFrame = still ?? frame + 1;
  const isStill = still !== undefined;
  const kb = isStill ? interpolate(t, [s.start, s.end], [1.06, 1.16]) : 1;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Img src={staticFile(`frames/f${pad(bgFrame)}.png`)} style={{ width: "100%", height: "100%", transform: `scale(${kb})`,
        filter: isStill ? "blur(14px) brightness(0.45)" : undefined }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.45) 100%)" }} />
      <Spectrum t={t} />
      <Meter t={t} frame={frame} />
      <Badge t={t} />
      <Why t={t} />
      <UseTitle t={t} />
      <Quartz t={t} />
      <Radio t={t} />
      <Bridge t={t} />
      <End t={t} />
      <Telop t={t} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: endFade }} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
