import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { Pill, useRise, useSpring } from "../common/parts";
import { TimedScene } from "../common/timeline";
import { C, CHAPTERS, GRAD, MODEL_ORDER, MODELS, PITFALLS, Scene, SHADOW, text } from "./theme";

type S = TimedScene<Scene>;

export const STAGE = { left: 300, top: 125, width: 1320, height: 680 };
const lineAt = (scene: S, i: number) => scene.lines[Math.min(i, scene.lines.length - 1)].from;

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => <div style={{ position: "absolute", ...STAGE }}>{children}</div>;
const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: C.white, borderRadius: 26, boxShadow: SHADOW, ...style }}>{children}</div>
);
const G: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: C.green }}>{children}</span>;

const Title: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 0 }) => {
  const r = useRise(0, 24);
  return <div style={{ position: "absolute", left: 0, top, width: STAGE.width, textAlign: "center", ...text(54, C.ink), whiteSpace: "nowrap", ...r }}>{children}</div>;
};

// ---------------- メガネのイラスト（SVG） ----------------

export const Glasses: React.FC<{
  width: number;
  frame?: "wayfarer" | "round" | "slim";
  color?: string;
  camera?: boolean;
  hud?: string; // レンズに浮かぶ文字
  screen?: boolean; // 大画面
  glow?: number;
}> = ({ width, frame = "wayfarer", color = "#1d2421", camera, hud, screen, glow = 1 }) => {
  const thick = frame === "slim" ? 3 : frame === "round" ? 6 : 10;
  const lens = (cx: number) =>
    frame === "round" ? (
      <circle cx={cx} cy={60} r={42} fill="rgba(180,210,230,0.25)" stroke={color} strokeWidth={thick} />
    ) : frame === "slim" ? (
      <rect x={cx - 48} y={24} width={96} height={70} rx={30} fill="rgba(180,230,210,0.2)" stroke={color} strokeWidth={thick} />
    ) : (
      <path d={`M${cx - 52} 26 H${cx + 52} Q${cx + 56} 26 ${cx + 54} 34 L${cx + 46} 82 Q${cx + 44} 98 ${cx + 26} 98 H${cx - 30} Q${cx - 48} 98 ${cx - 50} 82 L${cx - 56} 34 Q${cx - 58} 26 ${cx - 52} 26 Z`} fill="rgba(40,60,70,0.35)" stroke={color} strokeWidth={thick} strokeLinejoin="round" />
    );
  return (
    <svg width={width} height={width * 0.5} viewBox="0 0 300 150">
      {lens(82)}
      {lens(218)}
      <path d="M130 50 Q150 38 170 50" stroke={color} strokeWidth={thick} fill="none" />
      <path d={`M${frame === "wayfarer" ? 24 : 36} 40 L4 34`} stroke={color} strokeWidth={thick} />
      <path d={`M${frame === "wayfarer" ? 276 : 264} 40 L296 34`} stroke={color} strokeWidth={thick} />
      {camera ? (
        <>
          <circle cx={30} cy={38} r={7} fill="#0d1110" stroke="#5d6a66" strokeWidth={2} />
          <circle cx={270} cy={38} r={4} fill={glow > 0.5 ? "#ffffff" : "#999"} />
        </>
      ) : null}
      {hud ? (
        <text x={218} y={66} textAnchor="middle" fontSize={15} fontWeight={900} fill="#38e08a" opacity={glow} fontFamily="NotoSansJP">
          {hud}
        </text>
      ) : null}
      {screen ? <rect x={46} y={38} width={208} height={46} rx={4} fill="#6aa9e8" opacity={0.75 * glow} /> : null}
    </svg>
  );
};

// ---------------- オープニング：日本発売の年表 ----------------

export const HookScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const ev = scene.events ?? [];
  const sp = ev.map((e) => useSpring(lineAt(scene, e.at) + 2, { damping: 14 }));
  const t = useRise(0, 30);
  const g = useSpring(4, { damping: 12 });
  const barP = interpolate(frame, [lineAt(scene, 2), lineAt(scene, 4) + 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 10, width: STAGE.width, textAlign: "center", ...t }}>
        <div style={text(36, C.sub)}>2026年、AIメガネが</div>
        <div style={{ ...text(84, C.ink), lineHeight: 1.15 }}>
          一気に<G>日本上陸</G>
        </div>
      </div>
      <div style={{ position: "absolute", left: 460, top: 175, transform: `scale(${g})` }}>
        <Glasses width={400} camera glow={Math.sin(frame / 8) > 0 ? 1 : 0.3} />
      </div>
      {/* 年表 */}
      <div style={{ position: "absolute", left: 80, top: 430, width: 1160, height: 10, borderRadius: 5, background: C.line }}>
        <div style={{ width: `${barP * 100}%`, height: "100%", borderRadius: 5, background: GRAD }} />
      </div>
      {ev.map((e, i) => {
        const x = 80 + (1160 * (i + 0.5)) / ev.length;
        return (
          <div key={e.month} style={{ position: "absolute", left: x - 190, top: 400, width: 380, textAlign: "center", opacity: sp[i], transform: `translateY(${(1 - sp[i]) * 20}px)` }}>
            <div style={{ width: 70, height: 70, margin: "0 auto", borderRadius: 35, background: C.green, border: "6px solid #fff", boxShadow: SHADOW, display: "flex", alignItems: "center", justifyContent: "center", ...text(28, C.white) }}>{e.month}</div>
            <Card style={{ marginTop: 12, padding: "14px 10px" }}>
              <div style={{ ...text(30, C.ink), whiteSpace: "nowrap" }}>{e.name}</div>
              <div style={text(22, C.green, 700)}>{e.sub}</div>
            </Card>
          </div>
        );
      })}
    </Stage>
  );
};

// ---------------- 「同じ名前に別モノが3つ」 ----------------

export const WarningScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l2 = lineAt(scene, 2);
  const w = useSpring(2, { damping: 13 });
  const split = useSpring(l2 + 4, { damping: 16 });
  const kinds = [
    { t: "カメラ＆音声", c: C.green, p: { camera: true } },
    { t: "文字表示", c: C.teal, p: { hud: "翻訳", frame: "slim" as const } },
    { t: "大画面", c: C.gray, p: { screen: true, frame: "round" as const } },
  ];
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 20, width: STAGE.width, display: "flex", justifyContent: "center", opacity: w, transform: `scale(${0.92 + w * 0.08})` }}>
        <Card style={{ padding: "18px 40px", border: `4px solid ${C.red}` }}>
          <div style={text(44, C.ink)}>
            勢いで買うと<span style={{ color: C.red }}>「思ってたのと違う」</span>
          </div>
        </Card>
      </div>
      <div style={{ position: "absolute", left: 0, top: 170, width: STAGE.width, textAlign: "center", ...text(40, C.ink), opacity: frame >= l2 ? 1 : 0 }}>
        「スマートグラス」という名前に <G>3つの別モノ</G> が混ざっている
      </div>
      <div style={{ position: "absolute", left: 60, top: 260, width: 1200, display: "flex", justifyContent: "space-between" }}>
        {kinds.map((k, i) => (
          <div key={k.t} style={{ width: 360, textAlign: "center", opacity: frame >= l2 ? split : 0, transform: `translateX(${(1 - split) * (i - 1) * -360}px)` }}>
            <Card style={{ padding: "20px 0 22px", border: `4px solid ${k.c}` }}>
              <Glasses width={300} {...k.p} />
              <div style={{ ...text(34, k.c), marginTop: 4 }}>{k.t}</div>
            </Card>
          </div>
        ))}
      </div>
    </Stage>
  );
};

// ---------------- 目次 ----------------

export const AgendaScene: React.FC<{ scene: S }> = ({ scene }) => {
  const ps = scene.promises ?? [];
  const sp = ps.map((_, i) => useSpring(lineAt(scene, 1) + i * 10, { damping: 13 }));
  const list = CHAPTERS.slice(1);
  const ls = list.map((_, i) => useSpring(lineAt(scene, 2) + 4 + i * 6));
  return (
    <Stage>
      <Title>
        購入前の<G>完全ガイド</G>
      </Title>
      <div style={{ position: "absolute", left: 30, top: 110, width: 1260, display: "flex", gap: 22 }}>
        {ps.map((p, i) => (
          <Card key={p} style={{ flex: 1, padding: "28px 0 30px", textAlign: "center", opacity: 0.3 + sp[i] * 0.7, transform: `translateY(${(1 - sp[i]) * 20}px)` }}>
            <div style={text(28, C.green)}>{String(i + 1).padStart(2, "0")}</div>
            <div style={{ ...text(36, C.ink), whiteSpace: "nowrap" }}>{p}</div>
          </Card>
        ))}
      </div>
      <div style={{ position: "absolute", left: 30, top: 330, width: 1260, display: "flex", flexWrap: "wrap", gap: 12, justifyContent: "center" }}>
        {list.map((ch, i) => (
          <div key={ch} style={{ opacity: ls[i] }}>
            <Pill bg={C.white} color={C.ink} size={28} style={{ boxShadow: SHADOW }}>
              <span style={{ color: C.green }}>{String(i + 2).padStart(2, "0")}</span> {ch}
            </Pill>
          </div>
        ))}
      </div>
    </Stage>
  );
};

// ---------------- 3つのタイプ ----------------

export const TypesScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const ts = scene.types ?? [];
  const colors = [C.green, C.teal, C.gray];
  const props = [{ camera: true }, { hud: "こんにちは", frame: "slim" as const }, { screen: true, frame: "round" as const }];
  const sp = ts.map((t) => useSpring(lineAt(scene, t.at) + 2, { damping: 14 }));
  const base = useSpring(2);
  const cur = ts.reduce((acc, t, i) => (frame >= lineAt(scene, t.at) ? i : acc), -1);
  return (
    <Stage>
      <Title>
        まずは<G>3つのタイプ</G>を押さえる
      </Title>
      <div style={{ position: "absolute", left: 30, top: 95, width: 1260, display: "flex", gap: 22 }}>
        {ts.map((t, i) => {
          const on = cur === i;
          return (
            <Card
              key={t.name}
              style={{
                flex: 1,
                overflow: "hidden",
                opacity: base * (cur === -1 ? 1 : on ? 1 : sp[i] > 0.5 ? 0.6 : 0.35),
                transform: `scale(${on ? 1.03 : 1})`,
                border: `4px solid ${on ? colors[i] : C.white}`,
              }}
            >
              <div style={{ background: colors[i], ...text(26, C.white), padding: "10px 16px 12px", whiteSpace: "nowrap" }}>タイプ{t.no}｜{t.name}</div>
              <div style={{ padding: "12px 20px 20px", textAlign: "center" }}>
                <Glasses width={300} {...props[i]} glow={on ? (Math.sin(frame / 7) > 0 ? 1 : 0.4) : 1} />
                <div style={{ ...text(22, C.sub, 700), marginTop: 4, whiteSpace: "nowrap" }}>例：{t.rep}</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8, justifyContent: "center", marginTop: 12 }}>
                  {t.has.map((h) => (
                    <Pill key={h} bg={C.pale} color={C.green} size={22}>
                      ○ {h}
                    </Pill>
                  ))}
                  <Pill bg="#f2f2f2" color={C.sub} size={22}>
                    × {t.no_}
                  </Pill>
                </div>
                <div style={{ ...text(26, C.ink), marginTop: 14, whiteSpace: "nowrap" }}>{t.use}</div>
              </div>
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- 鉄則 ----------------

export const RuleScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const l2 = lineAt(scene, 2);
  const a = useSpring(l1 + 2, { damping: 14 });
  const b = useSpring(l2 + 2, { damping: 14 });
  const box = (want: string, ans: string, c: string, s: number, props: object) => (
    <Card style={{ flex: 1, padding: "26px 30px", opacity: 0.3 + s * 0.7, border: `4px solid ${s > 0.5 ? c : C.white}`, textAlign: "center" }}>
      <div style={text(28, C.sub, 700)}>欲しいのは…</div>
      <div style={{ ...text(42, C.ink), whiteSpace: "nowrap" }}>{want}</div>
      <Glasses width={280} {...props} />
      <div style={{ ...text(40, c) }}>→ {ans}</div>
    </Card>
  );
  return (
    <Stage>
      <Title>
        今回の主役は<G>タイプ1</G>と<G>タイプ2</G>
      </Title>
      <div style={{ position: "absolute", left: 60, top: 110, width: 1200, display: "flex", gap: 40 }}>
        {box("手ぶら撮影と音声AI", "タイプ1：カメラ＆音声", C.green, frame >= l1 ? a : 0, { camera: true })}
        {box("視界に文字・翻訳", "タイプ2：HUD 文字表示", C.teal, frame >= l2 ? b : 0, { hud: "次のスライド", frame: "slim" })}
      </div>
    </Stage>
  );
};

// ---------------- 4機種の比較表 ----------------

export const TableScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const rows = MODEL_ORDER.map((k) => MODELS[k]);
  const sp = rows.map((_, i) => useSpring(lineAt(scene, 1) + 4 + i * 8, { damping: 16 }));
  const priceOn = frame >= lineAt(scene, 2);
  const cols = ["機種", "タイプ", "価格（税込）", "重さ", "電池", "特徴"];
  const widths = [300, 210, 190, 140, 150, 270];
  return (
    <Stage>
      <Title>
        2026年 注目の<G>4機種</G>
      </Title>
      <Card style={{ position: "absolute", left: 20, top: 90, width: 1280, padding: "10px 10px 14px", overflow: "hidden" }}>
        <div style={{ display: "flex", background: C.deep, borderRadius: 14 }}>
          {cols.map((c, i) => (
            <div key={c} style={{ width: widths[i], padding: "12px 14px", ...text(24, C.light) }}>
              {c}
            </div>
          ))}
        </div>
        {rows.map((r, i) => (
          <div key={r.name} style={{ display: "flex", alignItems: "center", borderBottom: i < rows.length - 1 ? `2px solid ${C.line}` : undefined, opacity: sp[i], transform: `translateX(${(1 - sp[i]) * 30}px)` }}>
            <div style={{ width: widths[0], padding: "18px 14px", ...text(26, C.ink), whiteSpace: "nowrap" }}>{r.name}</div>
            <div style={{ width: widths[1], padding: "18px 14px" }}>
              <Pill bg={r.kindColor} size={18}>
                {r.kind}
              </Pill>
            </div>
            <div style={{ width: widths[2], padding: "18px 14px", ...text(28, priceOn ? C.red : C.ink), whiteSpace: "nowrap" }}>{r.price}</div>
            <div style={{ width: widths[3], padding: "18px 14px", ...text(24, C.ink, 700), whiteSpace: "nowrap" }}>{r.weight}</div>
            <div style={{ width: widths[4], padding: "18px 14px", ...text(24, C.ink, 700), whiteSpace: "nowrap" }}>{r.battery}</div>
            <div style={{ width: widths[5], padding: "18px 14px", ...text(21, C.sub, 700) }}>{r.feature}</div>
          </div>
        ))}
      </Card>
      <div style={{ position: "absolute", right: 20, top: 600, ...text(18, C.sub, 700) }}>※ 2026年11月時点。出典は概要欄（MoguraVR・ガジェナビ・財経新聞）</div>
    </Stage>
  );
};

// ---------------- 1機種ずつ ----------------

export const ModelScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const m = MODELS[scene.model!];
  const idx = MODEL_ORDER.indexOf(scene.model!);
  const enter = useSpring(0, { damping: 18 });
  const facts = m.facts.map((f) => useSpring(lineAt(scene, f.at) + 2, { damping: 14 }));
  const price = useSpring(lineAt(scene, scene.lines.length - 1) + 2, { damping: 12 });
  return (
    <Stage>
      {/* 左：イラストと名前 */}
      <div style={{ position: "absolute", left: 20, top: 10, width: 520, opacity: enter, transform: `translateX(${(1 - enter) * -40}px)` }}>
        <Card style={{ padding: "22px 26px 26px", textAlign: "center" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <Pill bg={C.deep} color={C.light} size={22}>
              {idx + 1} / 4
            </Pill>
            <Pill bg={m.kindColor} size={22}>
              {m.kind}
            </Pill>
          </div>
          <div style={{ margin: "14px 0 4px" }}>
            <Glasses width={440} frame={m.frame} camera={m.kindColor === C.green} hud={m.kindColor === C.teal ? "翻訳：Hello" : undefined} glow={Math.sin(frame / 9) > 0 ? 1 : 0.4} />
          </div>
          <div style={{ ...text(m.name.length > 14 ? 40 : 48, C.ink), whiteSpace: "nowrap" }}>{m.name}</div>
          <div style={{ ...text(24, C.sub, 700), marginTop: 6 }}>{m.feature}</div>
          <div style={{ marginTop: 18, transform: `scale(${0.9 + price * 0.1})`, opacity: 0.4 + price * 0.6 }}>
            <span style={{ ...text(26, C.sub, 700) }}>価格 </span>
            <span style={{ ...text(60, C.red) }}>{m.price}</span>
          </div>
        </Card>
        <div style={{ ...text(17, C.sub, 700), marginTop: 8 }}>※ 図はイメージ（実際の製品の形とは異なります）</div>
      </div>
      {/* 右：特徴 */}
      <div style={{ position: "absolute", left: 570, top: 10, width: 730 }}>
        {m.facts.map((f, i) => (
          <Card key={f.k + i} style={{ display: "flex", alignItems: "center", gap: 20, padding: "16px 24px", marginBottom: 12, opacity: 0.25 + facts[i] * 0.75, transform: `translateX(${(1 - facts[i]) * 30}px)` }}>
            <div style={{ ...text(22, C.green), width: 130, flexShrink: 0 }}>{f.k}</div>
            <div style={{ ...text(32, C.ink), whiteSpace: "nowrap" }}>{f.v}</div>
          </Card>
        ))}
      </div>
    </Stage>
  );
};

// ---------------- 5つの落とし穴 ----------------

export const PitfallScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const no = scene.no ?? 0;
  const big = useSpring(2, { damping: 13 });
  if (no === 0) {
    const items = PITFALLS.map((_, i) => useSpring(lineAt(scene, 1) + 4 + i * 8, { damping: 14 }));
    return (
      <Stage>
        <div style={{ position: "absolute", left: 0, top: 20, width: STAGE.width, textAlign: "center", transform: `scale(${0.9 + big * 0.1})`, opacity: big }}>
          <div style={text(40, C.sub)}>買う前に知っておきたい</div>
          <div style={text(90, C.ink)}>
            <span style={{ color: C.red }}>5つ</span>の落とし穴
          </div>
        </div>
        <div style={{ position: "absolute", left: 0, top: 230, width: STAGE.width, display: "flex", justifyContent: "center", gap: 18 }}>
          {PITFALLS.map((_, i) => (
            <div key={i} style={{ width: 120, height: 120, borderRadius: 24, background: C.white, boxShadow: SHADOW, border: `5px solid ${C.red}`, display: "flex", alignItems: "center", justifyContent: "center", ...text(60, C.red), opacity: items[i], transform: `translateY(${(1 - items[i]) * 30}px)` }}>
              {i + 1}
            </div>
          ))}
        </div>
      </Stage>
    );
  }
  const p = PITFALLS[no - 1];
  return (
    <Stage>
      {/* 左：一覧（今の番号を強調） */}
      <div style={{ position: "absolute", left: 20, top: 10, width: 400 }}>
        {PITFALLS.map((q, i) => {
          const on = i === no - 1;
          return (
            <div key={q.t} style={{ display: "flex", alignItems: "center", gap: 12, padding: "12px 16px", marginBottom: 10, borderRadius: 14, background: on ? C.white : "rgba(255,255,255,0.55)", boxShadow: on ? SHADOW : "none", border: `3px solid ${on ? C.red : "transparent"}`, opacity: i < no ? 1 : 0.5 }}>
              <div style={{ width: 40, height: 40, borderRadius: 20, flexShrink: 0, background: on ? C.red : i < no - 1 ? C.gray : C.line, display: "flex", alignItems: "center", justifyContent: "center", ...text(22, C.white) }}>{i + 1}</div>
              <div style={{ ...text(21, on ? C.ink : C.sub), lineHeight: 1.35 }}>{q.t}</div>
            </div>
          );
        })}
      </div>
      {/* 右：今の落とし穴 */}
      <div style={{ position: "absolute", left: 450, top: 10, width: 850, opacity: big, transform: `translateY(${(1 - big) * 30}px)` }}>
        <Card style={{ padding: "30px 40px 34px", border: `5px solid ${C.red}` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <div style={{ width: 84, height: 84, borderRadius: 20, background: C.red, display: "flex", alignItems: "center", justifyContent: "center", ...text(54, C.white) }}>{no}</div>
            <div style={text(26, C.red)}>落とし穴 {no}</div>
          </div>
          <div style={{ ...text(44, C.ink), marginTop: 14, lineHeight: 1.3, whiteSpace: "nowrap" }}>{p.t}</div>
          <div style={{ ...text(30, C.sub, 700), marginTop: 12 }}>{p.s}</div>
        </Card>
        <div style={{ marginTop: 22 }}>
          <PitfallVisual no={no} scene={scene} frame={frame} />
        </div>
      </div>
    </Stage>
  );
};

// 落とし穴ごとの小さな図
const PitfallVisual: React.FC<{ no: number; scene: S; frame: number }> = ({ no, scene, frame }) => {
  if (no === 1) {
    const l3 = lineAt(scene, 3);
    return (
      <div style={{ display: "flex", gap: 20 }}>
        <Card style={{ flex: 1, padding: "14px 20px", textAlign: "center" }}>
          <Glasses width={300} camera />
          <div style={text(24, C.ink)}>カメラ型：<span style={{ color: C.red }}>画面なし</span></div>
        </Card>
        <Card style={{ flex: 1, padding: "14px 20px", textAlign: "center", opacity: frame >= l3 ? 1 : 0.3 }}>
          <div style={{ height: 150, display: "flex", alignItems: "center", justifyContent: "center", ...text(26, C.sub, 700) }}>Meta Ray-Ban Display</div>
          <div style={text(24, C.ink)}>画面付き：<span style={{ color: C.red }}>日本発売予定なし</span></div>
        </Card>
      </div>
    );
  }
  if (no === 2) {
    const l3 = lineAt(scene, 3);
    const s = interpolate(frame, [l3, l3 + 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <Card style={{ padding: "20px 30px" }}>
        {[
          { t: "ふだんの軽いメガネ", g: 25, c: C.mint },
          { t: "Ray-Ban Meta（Gen 3）", g: 50, c: C.red },
        ].map((r, i) => (
          <div key={r.t} style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 10 }}>
            <div style={{ ...text(24, C.ink), width: 300, whiteSpace: "nowrap" }}>{r.t}</div>
            <div style={{ flex: 1, height: 34, borderRadius: 17, background: C.line }}>
              <div style={{ width: `${(r.g / 55) * 100 * (i === 0 ? 1 : s)}%`, height: "100%", borderRadius: 17, background: r.c }} />
            </div>
            <div style={{ ...text(26, C.ink), width: 90 }}>約{r.g}g</div>
          </div>
        ))}
        <div style={{ ...text(18, C.sub, 700) }}>※ ふだんのメガネは20g台の一例</div>
      </Card>
    );
  }
  if (no === 3) {
    return (
      <div style={{ display: "flex", gap: 20 }}>
        <Card style={{ flex: 1, padding: "20px 24px", border: `4px solid ${C.green}` }}>
          <div style={text(30, C.green)}>○ 日本語のライブ翻訳</div>
          <div style={text(22, C.sub, 700)}>2026年6月のアップデートで対応</div>
        </Card>
        <Card style={{ flex: 1, padding: "20px 24px", border: `4px solid ${C.red}` }}>
          <div style={{ ...text(30, C.red), whiteSpace: "nowrap" }}>× ライブAI</div>
          <div style={text(22, C.sub, 700)}>カメラで見て答える機能は英語のみ</div>
        </Card>
      </div>
    );
  }
  if (no === 4) {
    return (
      <div style={{ display: "flex", gap: 20 }}>
        <Card style={{ flex: 1, padding: "20px 24px", textAlign: "center" }}>
          <div style={text(40, C.red)}>「Hey Meta…」</div>
          <div style={text(22, C.sub, 700)}>静かな電車・カフェでは言いにくい</div>
        </Card>
        <Card style={{ flex: 1, padding: "20px 24px", textAlign: "center" }}>
          <div style={text(30, C.green)}>ボタン・タッチ・リング</div>
          <div style={text(22, C.sub, 700)}>声を出さない操作が合うか考える</div>
        </Card>
      </div>
    );
  }
  return (
    <div style={{ display: "flex", gap: 20 }}>
      <Card style={{ flex: 1, padding: "16px 24px", textAlign: "center" }}>
        <Glasses width={260} camera glow={Math.sin(frame / 6) > 0 ? 1 : 0.2} />
        <div style={text(24, C.ink)}>録画中は LED が光る</div>
      </Card>
      <Card style={{ flex: 1, padding: "20px 24px" }}>
        <div style={{ ...text(26, C.ink), marginBottom: 12 }}>周りの目が気になりやすい場所</div>
        <div style={{ display: "flex", gap: 10 }}>
          {["飲食店", "ジム", "オフィス"].map((t) => (
            <Pill key={t} bg={C.pale} color={C.ink} size={28}>
              {t}
            </Pill>
          ))}
        </div>
      </Card>
    </div>
  );
};

// ---------------- 診断チャート ----------------

const Node: React.FC<{ x: number; y: number; w: number; children: React.ReactNode; on: number; color?: string; result?: boolean }> = ({ x, y, w, children, on, color = C.green, result }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      padding: result ? "14px 16px" : "16px 18px",
      borderRadius: result ? 18 : 22,
      background: result ? color : C.white,
      boxShadow: SHADOW,
      border: `4px solid ${on > 0.5 ? color : C.white}`,
      opacity: 0.2 + on * 0.8,
      transform: `scale(${0.95 + on * 0.05})`,
      textAlign: "center",
      ...text(24, result ? C.white : C.ink),
      whiteSpace: "nowrap",
      lineHeight: 1.35,
    }}
  >
    {children}
  </div>
);

export const ChartScene: React.FC<{ scene: S }> = ({ scene }) => {
  const q1 = useSpring(lineAt(scene, 1) + 2);
  const r1 = useSpring(lineAt(scene, 2) + 2);
  const q2 = useSpring(lineAt(scene, 3) + 2);
  const r2 = useSpring(lineAt(scene, 4) + 2);
  const r3 = useSpring(lineAt(scene, 4) + 30);
  const q3 = useSpring(lineAt(scene, 5) + 2);
  const line = (x1: number, y1: number, x2: number, y2: number, on: number, label: string) => (
    <g opacity={0.2 + on * 0.8}>
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={C.mint} strokeWidth={5} />
      <text x={(x1 + x2) / 2 + 10} y={(y1 + y2) / 2} fontSize={22} fontWeight={900} fill={C.green} fontFamily="NotoSansJP">
        {label}
      </text>
    </g>
  );
  return (
    <Stage>
      <svg width={1320} height={680} style={{ position: "absolute", left: 0, top: 0 }}>
        {line(330, 120, 330, 200, r1, "YES")}
        {line(560, 70, 820, 70, q2, "NO")}
        {line(990, 120, 860, 200, r2, "YES")}
        {line(1050, 120, 1180, 200, r3, "NO")}
        {line(330, 330, 330, 430, q3, "")}
      </svg>
      <Node x={20} y={10} w={560} on={q1}>
        Q1　視界に<span style={{ color: C.teal }}>文字・翻訳字幕</span>を出したい？
      </Node>
      <Node x={150} y={200} w={360} on={r1} color={C.teal} result>
        Even Realities G2
        <br />
        <span style={{ fontSize: 20 }}>99,800円〜</span>
      </Node>
      <Node x={820} y={10} w={480} on={q2}>
        Q2　デザインと3K撮影は妥協しない？
      </Node>
      <Node x={640} y={200} w={400} on={r2} result>
        Ray-Ban Meta（Gen 3）
        <br />
        <span style={{ fontSize: 20 }}>78,980円〜</span>
      </Node>
      <Node x={1060} y={200} w={250} on={r3} result>
        Meta Glasses
        <br />
        <span style={{ fontSize: 20 }}>50,600円〜</span>
      </Node>
      <Node x={20} y={430} w={1280} on={q3} color={C.amber}>
        Q3　重さ50gは無理、軽さと国産のフィット感が最優先？ → <span style={{ color: C.amber }}>SABERA（約40g）</span>をチェック
      </Node>
    </Stage>
  );
};

// ---------------- 今買うべき人／待つべき人 ----------------

export const VerdictScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const head = useSpring(2, { damping: 13 });
  const buy = [1, 2, 3].map((i) => useSpring(lineAt(scene, i) + 2));
  const waitOn = useSpring(lineAt(scene, 5) + 2);
  const xr = useSpring(lineAt(scene, 6) + 2);
  const items = ["旅行や日常を手ぶらで撮りたい", "イヤホンとメガネを1本にしたい", "プレゼン・語学で文字表示を使う"];
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 0, width: STAGE.width, textAlign: "center", opacity: head }}>
        <div style={text(46, C.ink)}>
          2026年秋は <G>AIグラスの実用元年</G>
        </div>
      </div>
      <div style={{ position: "absolute", left: 30, top: 90, width: 1260, display: "flex", gap: 30, alignItems: "flex-start" }}>
        <Card style={{ flex: 1, overflow: "hidden", border: `4px solid ${C.green}` }}>
          <div style={{ background: C.green, ...text(36, C.white), textAlign: "center", padding: "14px 0 18px" }}>今買って満足しやすい人</div>
          <div style={{ padding: "10px 30px 20px" }}>
            {items.map((t, i) => (
              <div key={t} style={{ display: "flex", gap: 14, alignItems: "center", padding: "18px 0", borderBottom: i < 2 ? `2px solid ${C.line}` : undefined, opacity: 0.25 + buy[i] * 0.75 }}>
                <span style={text(32, C.green)}>◎</span>
                <span style={{ ...text(30, C.ink), whiteSpace: "nowrap" }}>{t}</span>
              </div>
            ))}
          </div>
        </Card>
        <Card style={{ flex: 1, overflow: "hidden", opacity: frame >= lineAt(scene, 4) ? 1 : 0.4, border: `4px solid ${frame >= lineAt(scene, 5) ? C.amber : C.white}` }}>
          <div style={{ background: C.amber, ...text(36, C.white), textAlign: "center", padding: "14px 0 18px" }}>まだ待っていい人</div>
          <div style={{ padding: "18px 30px 24px", opacity: 0.25 + waitOn * 0.75 }}>
            <div style={{ ...text(30, C.ink), lineHeight: 1.5 }}>カメラ＋カラー画面＋30g台の「完全体」が欲しい人</div>
            <div style={{ marginTop: 18, padding: "14px 18px", borderRadius: 16, background: C.pale, opacity: xr }}>
              <div style={text(24, C.green)}>2027年以降は選択肢が広がる</div>
              <div style={{ ...text(22, C.sub, 700), marginTop: 4 }}>Google の Android XR ＋ Gemini 対応グラスなど</div>
            </div>
          </div>
        </Card>
      </div>
    </Stage>
  );
};

// ---------------- まとめ（コメント・登録） ----------------

export const SummaryScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const a = useSpring(2, { damping: 13 });
  const cm = useSpring(lineAt(scene, 1) + 2, { damping: 13 });
  const sub = useSpring(lineAt(scene, 2) + 2, { damping: 13 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 60, top: 20, width: 1200, display: "flex", alignItems: "center", gap: 30, opacity: a }}>
        <Card style={{ flex: 1, padding: "20px", textAlign: "center", border: `4px solid ${C.green}` }}>
          <Glasses width={300} camera />
          <div style={{ ...text(30, C.green), whiteSpace: "nowrap" }}>カメラ＆音声の Ray-Ban Meta 派</div>
        </Card>
        <div style={text(56, C.sub)}>or</div>
        <Card style={{ flex: 1, padding: "20px", textAlign: "center", border: `4px solid ${C.teal}` }}>
          <Glasses width={300} frame="slim" hud="字幕" />
          <div style={{ ...text(30, C.teal), whiteSpace: "nowrap" }}>文字表示の Even G2 派</div>
        </Card>
      </div>
      {frame >= lineAt(scene, 1) ? (
        <div style={{ position: "absolute", left: 0, top: 360, width: STAGE.width, display: "flex", justifyContent: "center", opacity: cm }}>
          <Card style={{ padding: "16px 36px" }}>
            <div style={text(34, C.ink)}>検証してほしい機種を <span style={{ color: C.green }}>コメント</span> で教えてね</div>
          </Card>
        </div>
      ) : null}
      {frame >= lineAt(scene, 2) ? (
        <div style={{ position: "absolute", left: 0, top: 480, width: STAGE.width, display: "flex", justifyContent: "center", opacity: sub, transform: `translateY(${(1 - sub) * 20}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, background: C.deep, borderRadius: 24, padding: "16px 40px 20px", boxShadow: SHADOW }}>
            <div style={{ width: 50, height: 36, borderRadius: 10, background: "#ff3b3b", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: 0, height: 0, borderTop: "9px solid transparent", borderBottom: "9px solid transparent", borderLeft: `15px solid ${C.white}`, marginLeft: 3 }} />
            </div>
            <div style={text(42, C.white)}>高評価・チャンネル登録よろしく</div>
          </div>
        </div>
      ) : null}
    </Stage>
  );
};

export const SCENES: Record<Scene["type"], React.FC<{ scene: S }>> = {
  hook: HookScene,
  warning: WarningScene,
  agenda: AgendaScene,
  types: TypesScene,
  rule: RuleScene,
  table: TableScene,
  model: ModelScene,
  pitfall: PitfallScene,
  chart: ChartScene,
  verdict: VerdictScene,
  summary: SummaryScene,
};
