import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { AppIcon, Pill, useRise, useSpring } from "../common/parts";
import { TimedScene } from "../common/timeline";
import { C, CHAPTERS, GRAD, Scene, SHADOW, text } from "./theme";

type S = TimedScene<Scene>;

// ステージ（横動画：左右にキャラ、下にテロップ）
export const STAGE = { left: 300, top: 125, width: 1320, height: 680 };

// シーン内の i 番目のセリフの開始フレーム
const lineAt = (scene: S, i: number) => scene.lines[Math.min(i, scene.lines.length - 1)].from;

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => <div style={{ position: "absolute", ...STAGE }}>{children}</div>;

const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: C.white, borderRadius: 26, boxShadow: SHADOW, ...style }}>{children}</div>
);

// 蛍光ペンを引いたような強調
const Marker: React.FC<{ children: React.ReactNode; on?: number }> = ({ children, on = 1 }) => (
  <span style={{ background: `linear-gradient(transparent 58%, ${C.lemon} 58%)`, backgroundSize: `${on * 100}% 100%`, backgroundRepeat: "no-repeat" }}>{children}</span>
);

const G: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: C.green }}>{children}</span>;

const RichTitle: React.FC<{ s: string; size?: number }> = ({ s, size = 54 }) => (
  <span style={{ ...text(size, C.ink), whiteSpace: "nowrap" }}>
    {s.split(/(<g>.*?<\/g>)/).map((p, i) => (p.startsWith("<g>") ? <G key={i}>{p.slice(3, -4)}</G> : <React.Fragment key={i}>{p}</React.Fragment>))}
  </span>
);

const Title: React.FC<{ s: string; top?: number }> = ({ s, top = 0 }) => {
  const r = useRise(0, 24);
  return (
    <div style={{ position: "absolute", left: 0, top, width: STAGE.width, textAlign: "center", ...r }}>
      <RichTitle s={s} />
    </div>
  );
};

const ImageTag: React.FC = () => (
  <div style={{ position: "absolute", right: 16, top: 14, ...text(20, C.sub, 700), background: "rgba(255,255,255,0.92)", borderRadius: 8, padding: "2px 10px 4px" }}>イメージ</div>
);

// ---------------- アイコン ----------------

const ICONS: Record<string, React.ReactNode> = {
  mail: (
    <svg width={60} height={60} viewBox="0 0 24 24">
      <rect x="3" y="5" width="18" height="14" rx="2.5" fill={C.green} />
      <path d="M4 7l8 6 8-6" stroke="#fff" strokeWidth="2" fill="none" strokeLinejoin="round" />
    </svg>
  ),
  chat: (
    <svg width={60} height={60} viewBox="0 0 24 24">
      <path d="M4 5h16v11H9l-5 4z" fill="#5aa7d8" strokeLinejoin="round" />
      <circle cx="9" cy="10.5" r="1.3" fill="#fff" />
      <circle cx="12.5" cy="10.5" r="1.3" fill="#fff" />
      <circle cx="16" cy="10.5" r="1.3" fill="#fff" />
    </svg>
  ),
  translate: (
    <svg width={60} height={60} viewBox="0 0 24 24">
      <rect x="2" y="4" width="12" height="11" rx="2" fill="#e0a63a" />
      <text x="8" y="13" fontSize="8" fontWeight="900" fill="#fff" textAnchor="middle" fontFamily="NotoSansJP">あ</text>
      <rect x="10" y="9" width="12" height="11" rx="2" fill="#2e9c62" />
      <text x="16" y="18" fontSize="8" fontWeight="900" fill="#fff" textAnchor="middle">A</text>
    </svg>
  ),
  image: (
    <svg width={60} height={60} viewBox="0 0 24 24">
      <rect x="3" y="5" width="18" height="14" rx="2" fill="#b27ad8" />
      <circle cx="9" cy="10" r="2" fill="#fff" />
      <path d="M4 18l5-5 4 4 3-3 4 4" stroke="#fff" strokeWidth="2" fill="none" />
    </svg>
  ),
  code: (
    <svg width={60} height={60} viewBox="0 0 24 24">
      <rect x="2" y="4" width="20" height="16" rx="3" fill="#1d2622" />
      <path d="M9 9l-3 3 3 3M15 9l3 3-3 3" stroke={C.light} strokeWidth="2" fill="none" strokeLinecap="round" />
    </svg>
  ),
};

// ---------------- オープニング ----------------

const FLOAT = [
  { t: "文章", x: 120, y: 80 },
  { t: "画像", x: 1060, y: 60 },
  { t: "翻訳", x: 70, y: 380 },
  { t: "要約", x: 1120, y: 360 },
  { t: "コード", x: 300, y: 500 },
  { t: "アイデア", x: 900, y: 520 },
];

export const HookScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const promAt = lineAt(scene, 3);
  const title = useSpring(4, { damping: 12 });
  const show = frame >= promAt;
  const fade = interpolate(frame, [promAt - 6, promAt + 4], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const promTitle = useSpring(promAt);
  const promS = (scene.promises ?? []).map((_, i) => useSpring(promAt + 8 + i * 8, { damping: 13 }));
  const floatS = FLOAT.map((_, i) => useSpring(10 + i * 5, { damping: 12 }));
  return (
    <Stage>
      {!show || fade > 0
        ? FLOAT.map((f, i) => (
            <div key={f.t} style={{ position: "absolute", left: f.x, top: f.y + Math.sin((frame + i * 20) / 18) * 10, opacity: floatS[i] * fade, transform: `scale(${floatS[i]})` }}>
              <Pill bg={C.white} color={C.green} size={32} style={{ boxShadow: SHADOW, border: `3px solid ${C.pale}` }}>
                {f.t}
              </Pill>
            </div>
          ))
        : null}
      {!show || fade > 0 ? (
        <div style={{ position: "absolute", left: 0, top: 170, width: STAGE.width, textAlign: "center", opacity: fade, transform: `scale(${0.9 + title * 0.1})` }}>
          <div style={text(40, C.sub)}>今さら聞けない</div>
          <div style={{ ...text(150, C.ink), lineHeight: 1.1 }}>
            <Marker on={title}>生成AI</Marker>
          </div>
          <div style={text(48, C.green)}>ってなに？</div>
        </div>
      ) : null}
      {show ? (
        <div style={{ position: "absolute", left: 0, top: 60, width: STAGE.width, textAlign: "center" }}>
          <div style={{ ...text(60, C.ink), opacity: promTitle }}>
            この動画で<G>わかること</G>
          </div>
          <div style={{ display: "flex", justifyContent: "center", gap: 24, marginTop: 50 }}>
            {(scene.promises ?? []).map((p, i) => (
              <Card key={p} style={{ width: 280, padding: "34px 0 38px", opacity: promS[i], transform: `translateY(${(1 - promS[i]) * 30}px)` }}>
                <div style={text(30, C.green)}>{String(i + 1).padStart(2, "0")}</div>
                <div style={{ ...text(36, C.ink), marginTop: 6, whiteSpace: "nowrap" }}>{p}</div>
              </Card>
            ))}
          </div>
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------- 目次 ----------------

export const AgendaScene: React.FC<{ scene: S }> = ({ scene }) => {
  const list = CHAPTERS.slice(1);
  const span = Math.max(30, lineAt(scene, 1) + scene.lines[scene.lines.length - 1].duration - 10);
  return (
    <Stage>
      <Title s="今日の<g>目次</g>" />
      <div style={{ position: "absolute", left: 220, top: 100, width: 880, display: "flex", flexWrap: "wrap", gap: 14 }}>
        {list.map((ch, i) => {
          const s = useSpring(4 + (span * i) / list.length, { damping: 16 });
          return (
            <div
              key={ch}
              style={{
                width: 430,
                display: "flex",
                alignItems: "center",
                gap: 18,
                padding: "14px 22px",
                borderRadius: 16,
                background: C.white,
                boxShadow: SHADOW,
                opacity: s,
                transform: `translateX(${(1 - s) * 40}px)`,
              }}
            >
              <div style={{ ...text(28, C.green), width: 50 }}>{String(i + 2).padStart(2, "0")}</div>
              <div style={{ ...text(34, C.ink), whiteSpace: "nowrap" }}>{ch}</div>
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- 左右比較 ----------------

export const CompareScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const rAt = lineAt(scene, scene.rightAt ?? 1);
  const cols = [scene.left!, scene.right!];
  const colColor = (c: string) => (c === "green" ? C.green : C.gray);
  const sp = cols.map((_, ci) => [useSpring(ci * 6), ci === 0 ? 1 : useSpring(rAt)]);
  return (
    <Stage>
      {scene.title ? <Title s={scene.title} /> : null}
      <div style={{ position: "absolute", left: 30, top: 100, width: 1260, display: "flex", gap: 30, alignItems: "flex-start" }}>
        {cols.map((col, ci) => {
          const [base, on] = sp[ci];
          return (
            <Card
              key={col.title}
              style={{
                flex: 1,
                overflow: "hidden",
                opacity: base * (0.35 + on * 0.65),
                transform: `translateY(${(1 - base) * 40}px) scale(${0.97 + on * 0.03})`,
                border: `4px solid ${on > 0.5 && ci === 1 ? colColor(col.color) : C.white}`,
              }}
            >
              <div style={{ background: colColor(col.color), ...text(40, C.white), textAlign: "center", padding: "18px 0 22px" }}>{col.title}</div>
              <div style={{ padding: "8px 34px 18px", minHeight: 330 }}>
                {col.items.map((item, i) => {
                  const p = useSpring((ci === 0 ? lineAt(scene, 1) + 6 : rAt + 4) + i * 10);
                  return (
                    <div
                      key={item}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 16,
                        padding: "22px 0",
                        borderBottom: i < col.items.length - 1 ? `2px solid ${C.line}` : undefined,
                        opacity: 0.25 + p * 0.75,
                      }}
                    >
                      <span style={text(36, colColor(col.color))}>{ci === 1 ? "◎" : "・"}</span>
                      <span style={{ ...text(36, C.ink), whiteSpace: "nowrap" }}>{ci === 1 && frame >= rAt ? <Marker on={p}>{item}</Marker> : item}</span>
                    </div>
                  );
                })}
              </div>
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- しくみ：次の言葉を予想する ----------------

export const PredictScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const l2 = lineAt(scene, 2);
  const l3 = lineAt(scene, 3);
  const l4 = lineAt(scene, 4);
  const l6 = lineAt(scene, 6);
  const cands = scene.candidates ?? [];
  const llm = useSpring(l1 + 2, { damping: 14 });
  const bars = cands.map((_, i) => useSpring(l3 + 6 + i * 5, { damping: 18 }));
  // くり返し：次々と言葉がつながっていく
  const chain = ["今日は", "とても", "いい天気", "なので", "散歩に", "行こう"];
  const nChain = frame < l4 ? 0 : Math.min(chain.length, 2 + Math.floor((frame - l4) / 14));
  const learn = useSpring(l6 + 2, { damping: 14 });
  return (
    <Stage>
      <Title s="生成AIは <g>次の言葉</g> を予想している" />
      {/* 大規模言語モデル */}
      <div style={{ position: "absolute", left: 40, top: 110, width: 420, opacity: llm, transform: `translateY(${(1 - llm) * 30}px)` }}>
        <Card style={{ padding: "26px 28px", textAlign: "center", border: `4px solid ${C.pale}` }}>
          <div style={text(24, C.sub, 700)}>中身は</div>
          <div style={{ ...text(42, C.ink), whiteSpace: "nowrap" }}>大規模言語モデル</div>
          <div style={{ ...text(26, C.green, 700), marginTop: 4 }}>LLM（Large Language Model）</div>
          {/* 脳のようなネットワーク */}
          <svg width={300} height={150} viewBox="0 0 300 150" style={{ marginTop: 10 }}>
            {[0, 1, 2].map((col) =>
              [0, 1, 2, 3].map((row) => {
                const x = 50 + col * 100;
                const y = 20 + row * 37;
                return (
                  <g key={`${col}-${row}`}>
                    {col < 2
                      ? [0, 1, 2, 3].map((r2) => (
                          <line key={r2} x1={x} y1={y} x2={x + 100} y2={20 + r2 * 37} stroke={C.mint} strokeWidth={1.5} opacity={0.3 + 0.7 * Math.abs(Math.sin((frame + col * 7 + row * 3 + r2) / 10))} />
                        ))
                      : null}
                    <circle cx={x} cy={y} r={10} fill={C.green} />
                  </g>
                );
              }),
            )}
          </svg>
        </Card>
      </div>
      {/* 予想の確率（イメージ） */}
      <div style={{ position: "absolute", left: 500, top: 110, width: 790 }}>
        <Card style={{ padding: "24px 30px 26px", position: "relative", opacity: frame >= l2 ? 1 : 0.35 }}>
          <ImageTag />
          <div style={{ ...text(26, C.sub, 700) }}>入力</div>
          <div style={{ ...text(46, C.ink), marginTop: 4 }}>
            「{scene.prompt}<span style={{ color: C.green }}>{frame % 20 < 10 ? "｜" : " "}</span>」の次は？
          </div>
          <div style={{ marginTop: 14 }}>
            {cands.map((c, i) => {
              const chosen = i === 0 && frame >= l3 + 40;
              return (
                <div key={c.w} style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 10 }}>
                  <div style={{ ...text(32, chosen ? C.green : C.ink), width: 170, whiteSpace: "nowrap" }}>{c.w}</div>
                  <div style={{ flex: 1, height: 30, borderRadius: 15, background: C.line, overflow: "hidden" }}>
                    <div style={{ width: `${c.p * 2 * bars[i]}%`, height: "100%", borderRadius: 15, background: chosen ? GRAD : C.mint }} />
                  </div>
                  <div style={{ ...text(28, C.sub), width: 70, textAlign: "right" }}>{Math.round(c.p * bars[i])}%</div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>
      {/* くり返してつなぐ */}
      <div style={{ position: "absolute", left: 40, top: 480, width: 1250, display: "flex", alignItems: "center", gap: 10, flexWrap: "nowrap", opacity: frame >= l4 ? 1 : 0 }}>
        {chain.slice(0, nChain).map((w, i) => (
          <React.Fragment key={i}>
            <div style={{ ...text(34, C.ink), background: i === nChain - 1 ? C.lemon : C.white, borderRadius: 14, padding: "8px 18px 10px", boxShadow: SHADOW, whiteSpace: "nowrap" }}>{w}</div>
            {i < nChain - 1 ? <div style={text(30, C.green)}>→</div> : null}
          </React.Fragment>
        ))}
      </div>
      {frame >= l6 ? (
        <div style={{ position: "absolute", left: 0, top: 590, width: STAGE.width, display: "flex", justifyContent: "center", opacity: learn }}>
          <Pill bg={C.deep} color={C.light} size={30}>
            大量の文章から「言葉のつながり方」を学んでいる
          </Pill>
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------- カード並び ----------------

export const CardsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const items = scene.items ?? [];
  const cols = scene.cols ?? 4;
  const gap = 20;
  const w = (1260 - gap * (cols - 1)) / cols;
  return (
    <Stage>
      {scene.title ? <Title s={scene.title} /> : null}
      <div style={{ position: "absolute", left: 30, top: 150, width: 1260, display: "flex", flexWrap: "wrap", gap }}>
        {items.map((it, i) => {
          const at = lineAt(scene, it.at);
          const base = useSpring(4 + i * 3);
          const lit = useSpring(at + 2, { damping: 14 });
          const active = frame >= at;
          return (
            <Card
              key={it.title}
              style={{
                width: w,
                padding: scene.numbered ? "26px 8px 28px" : "30px 10px 32px",
                textAlign: "center",
                opacity: base * (0.4 + lit * 0.6),
                transform: `translateY(${(1 - base) * 30 - lit * 8}px)`,
                border: `4px solid ${active && lit > 0.5 ? C.green : C.white}`,
              }}
            >
              {scene.numbered ? (
                <div style={{ width: 64, height: 64, margin: "0 auto", borderRadius: 32, background: GRAD, display: "flex", alignItems: "center", justifyContent: "center", ...text(32, C.white) }}>{i + 1}</div>
              ) : it.icon && ICONS[it.icon] ? (
                <div style={{ display: "flex", justifyContent: "center" }}>{ICONS[it.icon]}</div>
              ) : null}
              {it.kicker ? <div style={{ ...text(22, C.sub, 700), marginTop: 10 }}>{it.kicker}</div> : null}
              <div style={{ ...text(scene.numbered ? 28 : 34, C.ink), marginTop: scene.numbered ? 14 : 4, whiteSpace: "nowrap" }}>{it.title}</div>
              {it.sub ? <div style={{ ...text(22, C.green, 700), marginTop: 8, whiteSpace: "nowrap" }}>{it.sub}</div> : null}
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- 代表的なサービス ----------------

export const ServicesScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l3 = lineAt(scene, 3);
  const l5 = lineAt(scene, 5);
  const svcs = scene.services ?? [];
  const sp = svcs.map((s, i) => {
    const at = lineAt(scene, s.at);
    const sameIdx = svcs.filter((x, j) => j < i && x.at === s.at).length;
    return useSpring(at + 4 + sameIdx * 18, { damping: 13 });
  });
  const free = useSpring(l3 + 4, { damping: 12 });
  const fit = useSpring(l5 + 4, { damping: 12 });
  return (
    <Stage>
      <Title s="代表的な <g>生成AIサービス</g>" />
      <div style={{ position: "absolute", left: 30, top: 130, width: 1260, display: "flex", gap: 24 }}>
        {svcs.map((s, i) => (
          <Card key={s.name} style={{ flex: 1, padding: "34px 0 34px", textAlign: "center", opacity: 0.25 + sp[i] * 0.75, transform: `translateY(${(1 - sp[i]) * 30}px)` }}>
            <div style={{ display: "flex", justifyContent: "center" }}>
              {s.icon ? (
                <AppIcon icon={s.icon} color={s.color} size={110} />
              ) : (
                <div style={{ width: 110, height: 110, borderRadius: 29, background: s.color, display: "flex", alignItems: "center", justifyContent: "center", ...text(64, C.white) }}>{s.letter}</div>
              )}
            </div>
            <div style={{ ...text(44, C.ink), marginTop: 18 }}>{s.name}</div>
            <div style={text(26, C.sub, 700)}>{s.maker}</div>
            <div style={{ marginTop: 16, opacity: free }}>
              <Pill bg={C.pale} color={C.green} size={24}>
                無料で始められる
              </Pill>
            </div>
          </Card>
        ))}
      </div>
      {frame >= l5 ? (
        <div style={{ position: "absolute", left: 0, top: 520, width: STAGE.width, display: "flex", justifyContent: "center", opacity: fit, transform: `translateY(${(1 - fit) * 20}px)` }}>
          <Card style={{ padding: "18px 40px" }}>
            <div style={text(36, C.ink)}>
              得意なことは少しずつ違う → <Marker>使ってみて合うものを</Marker>
            </div>
          </Card>
        </div>
      ) : null}
      <div style={{ position: "absolute", right: 10, top: 640, ...text(18, C.sub, 700) }}>※ 2026年11月時点。並びは順不同</div>
    </Stage>
  );
};

// ---------------- 注意点 ----------------

export const CautionsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const items = scene.items ?? [];
  const sp = items.map((it) => useSpring(lineAt(scene, it.at) + 2, { damping: 14 }));
  const base = useSpring(2);
  const last = lineAt(scene, scene.lines.length - 1);
  const fin = useSpring(last + 2, { damping: 12 });
  return (
    <Stage>
      <Title s="使う前に知っておきたい <g>4つの注意点</g>" />
      <div style={{ position: "absolute", left: 30, top: 100, width: 1260, display: "flex", flexWrap: "wrap", gap: 20 }}>
        {items.map((it, i) => {
          const on = frame >= lineAt(scene, it.at);
          return (
            <Card
              key={it.title}
              style={{
                width: 620,
                padding: "24px 28px",
                display: "flex",
                gap: 20,
                alignItems: "center",
                opacity: base * (0.35 + sp[i] * 0.65),
                border: `4px solid ${on ? (i === 0 ? C.red : C.green) : C.white}`,
              }}
            >
              <div style={{ width: 70, height: 70, borderRadius: 35, flexShrink: 0, background: i === 0 ? C.red : C.green, display: "flex", alignItems: "center", justifyContent: "center", ...text(40, C.white) }}>!</div>
              <div>
                <div style={{ ...text(36, C.ink), whiteSpace: "nowrap" }}>{it.title}</div>
                <div style={{ ...text(23, C.sub, 700), marginTop: 6 }}>{it.sub}</div>
              </div>
            </Card>
          );
        })}
      </div>
      {frame >= last ? (
        <div style={{ position: "absolute", left: 0, top: 470, width: STAGE.width, display: "flex", justifyContent: "center", opacity: fin, transform: `scale(${0.9 + fin * 0.1})` }}>
          <Pill bg={C.deep} color={C.light} size={40} style={{ padding: "12px 36px 16px" }}>
            大事なことは自分で確かめる
          </Pill>
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------- 頼み方：悪い例 → よい例（チャット画面のイメージ） ----------------

const Bubble: React.FC<{ who: "me" | "ai"; children: React.ReactNode; show: number; tone?: "bad" | "good" }> = ({ who, children, show, tone }) => (
  <div style={{ display: "flex", justifyContent: who === "me" ? "flex-end" : "flex-start", marginTop: 12, opacity: show, transform: `translateY(${(1 - show) * 16}px)` }}>
    <div
      style={{
        maxWidth: 520,
        padding: "14px 18px",
        borderRadius: 18,
        borderBottomRightRadius: who === "me" ? 4 : 18,
        borderBottomLeftRadius: who === "ai" ? 4 : 18,
        background: who === "me" ? (tone === "bad" ? "#fde7e8" : C.pale) : "#f2f4f3",
        ...text(23, C.ink, 700),
        lineHeight: 1.5,
        whiteSpace: "pre-line",
      }}
    >
      {children}
    </div>
  </div>
);

export const ChatScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l2 = lineAt(scene, 2);
  const l3 = lineAt(scene, 3);
  const b1 = useSpring(l2 + 4);
  const b2 = useSpring(l2 + 26);
  const g1 = useSpring(l3 + 4);
  const g2 = useSpring(l3 + 40);
  const leftOn = useSpring(4);
  const rightOn = useSpring(l3, { damping: 16 });
  const panel = (title: string, color: string, children: React.ReactNode, on: number) => (
    <Card style={{ flex: 1, height: 560, overflow: "hidden", opacity: 0.35 + on * 0.65, border: `4px solid ${on > 0.5 ? color : C.white}`, position: "relative" }}>
      <div style={{ background: color, ...text(32, C.white), padding: "12px 24px 14px" }}>{title}</div>
      <div style={{ padding: "6px 22px" }}>{children}</div>
      <ImageTag />
    </Card>
  );
  return (
    <Stage>
      <div style={{ position: "absolute", left: 30, top: 10, width: 1260, display: "flex", gap: 26 }}>
        {panel(
          "△ ざっくり頼む",
          C.gray,
          <>
            <Bubble who="me" show={b1} tone="bad">
              {scene.bad}
            </Bubble>
            <Bubble who="ai" show={b2}>
              {scene.badReply}
            </Bubble>
          </>,
          frame < l3 ? leftOn : 0.4,
        )}
        {panel(
          "◎ くわしく頼む",
          C.green,
          <>
            <Bubble who="me" show={g1} tone="good">
              {scene.good}
            </Bubble>
            <Bubble who="ai" show={g2}>
              {scene.goodReply}
            </Bubble>
          </>,
          frame >= l3 ? rightOn : 0,
        )}
      </div>
    </Stage>
  );
};

// ---------------- はじめ方 ----------------

export const StepsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const steps = scene.steps ?? [];
  const sp = steps.map((s) => useSpring(lineAt(scene, s.at) + 2, { damping: 14 }));
  const exAt = lineAt(scene, 4);
  const ex = (scene.examples ?? []).map((_, i) => useSpring(exAt + 4 + i * 10, { damping: 14 }));
  return (
    <Stage>
      <Title s="今日からできる <g>3ステップ</g>" />
      <div style={{ position: "absolute", left: 30, top: 110, width: 1260, display: "flex", alignItems: "center", gap: 14 }}>
        {steps.map((st, i) => (
          <React.Fragment key={st.title}>
            <Card style={{ flex: 1, padding: "26px 20px", textAlign: "center", opacity: 0.3 + sp[i] * 0.7, transform: `translateY(${(1 - sp[i]) * 20}px)`, border: `4px solid ${frame >= lineAt(scene, st.at) ? C.green : C.white}` }}>
              <div style={text(26, C.green)}>STEP {i + 1}</div>
              <div style={{ ...text(40, C.ink), marginTop: 4, whiteSpace: "nowrap" }}>{st.title}</div>
              <div style={{ ...text(22, C.sub, 700), marginTop: 6, whiteSpace: "nowrap" }}>{st.sub}</div>
            </Card>
            {i < steps.length - 1 ? <div style={text(40, C.mint)}>▶</div> : null}
          </React.Fragment>
        ))}
      </div>
      <div style={{ position: "absolute", left: 30, top: 340, width: 1260 }}>
        <div style={{ ...text(28, C.sub, 700), marginBottom: 12, opacity: frame >= exAt ? 1 : 0 }}>最初の質問の例</div>
        <div style={{ display: "flex", gap: 18 }}>
          {(scene.examples ?? []).map((e, i) => (
            <div key={e} style={{ flex: 1, opacity: ex[i], transform: `translateY(${(1 - ex[i]) * 20}px)` }}>
              <div style={{ background: C.pale, borderRadius: 18, padding: "18px 20px", ...text(26, C.ink, 700), lineHeight: 1.5 }}>「{e}」</div>
            </div>
          ))}
        </div>
      </div>
    </Stage>
  );
};

// ---------------- よくある誤解：Q → A（×→〇） ----------------

export const MythsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const ms = scene.myths ?? [];
  // 質問は該当セリフで、答えは次のセリフで出す
  const q = ms.map((m) => useSpring(lineAt(scene, m.at) + 2, { damping: 14 }));
  const a = ms.map((m) => useSpring(lineAt(scene, m.at + 1) + 4, { damping: 14 }));
  return (
    <Stage>
      <Title s="よくある <g>3つの誤解</g>" />
      <div style={{ position: "absolute", left: 30, top: 100, width: 1260 }}>
        {ms.map((m, i) => {
          const answered = frame >= lineAt(scene, m.at + 1);
          return (
            <Card key={m.q} style={{ display: "flex", alignItems: "center", gap: 20, padding: "18px 26px", marginBottom: 16, opacity: 0.3 + q[i] * 0.7, transform: `translateX(${(1 - q[i]) * 30}px)` }}>
              <div style={{ width: 60, height: 60, borderRadius: 30, flexShrink: 0, background: answered ? C.green : C.gray, display: "flex", alignItems: "center", justifyContent: "center", ...text(30, C.white) }}>
                {answered ? "〇" : "？"}
              </div>
              <div style={{ width: 470, flexShrink: 0 }}>
                <div style={{ ...text(32, answered ? C.sub : C.ink), whiteSpace: "nowrap", textDecoration: answered ? "line-through" : "none", textDecorationColor: C.red }}>{m.q}</div>
              </div>
              <div style={{ flex: 1, opacity: a[i], transform: `translateX(${(1 - a[i]) * 20}px)` }}>
                <div style={{ ...text(26, C.ink, 700), lineHeight: 1.45 }}>
                  <Marker on={a[i]}>{m.a}</Marker>
                </div>
              </div>
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- これからのAI：答える → 作る → 動く ----------------

export const FutureScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const st = scene.stages ?? [];
  const sp = st.map((s) => useSpring(lineAt(scene, s.at) + 4, { damping: 13 }));
  const exAt = lineAt(scene, 3);
  const ex = useSpring(exAt + 4, { damping: 14 });
  return (
    <Stage>
      <Title s="AI は <g>「答える」から「動く」へ</g>" />
      <div style={{ position: "absolute", left: 40, top: 130, width: 1240, display: "flex", alignItems: "flex-end", gap: 20 }}>
        {st.map((s, i) => (
          <React.Fragment key={s.t}>
            <Card
              style={{
                flex: 1,
                padding: "26px 20px",
                textAlign: "center",
                height: 200 + i * 60,
                display: "flex",
                flexDirection: "column",
                justifyContent: "center",
                opacity: 0.25 + sp[i] * 0.75,
                transform: `translateY(${(1 - sp[i]) * 30}px)`,
                border: `4px solid ${i === st.length - 1 && frame >= lineAt(scene, s.at) ? C.green : C.white}`,
                background: i === st.length - 1 ? C.pale : C.white,
              }}
            >
              <div style={text(24, C.green)}>STEP {i + 1}</div>
              <div style={{ ...text(64, C.ink), lineHeight: 1.1 }}>{s.t}</div>
              <div style={{ ...text(24, C.sub, 700), marginTop: 8, whiteSpace: "nowrap" }}>{s.s}</div>
            </Card>
            {i < st.length - 1 ? <div style={{ ...text(44, C.mint), marginBottom: 90 + i * 30 }}>▶</div> : null}
          </React.Fragment>
        ))}
      </div>
      {frame >= exAt ? (
        <div style={{ position: "absolute", left: 0, top: 540, width: STAGE.width, display: "flex", justifyContent: "center", gap: 18, opacity: ex }}>
          {["Codex：コードを直してテスト", "パソコンを操作する AI"].map((t) => (
            <Pill key={t} bg={C.deep} color={C.light} size={28}>
              {t}
            </Pill>
          ))}
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------- まとめ ----------------

export const SummaryScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const pts = scene.points ?? [];
  // 2〜4つ目のセリフで要点を順に（最初の2つは1つ目のセリフで）
  const ats = [lineAt(scene, 1), lineAt(scene, 1) + 20, lineAt(scene, 2), lineAt(scene, 3)];
  const sp = pts.map((_, i) => useSpring((ats[i] ?? 0) + 2, { damping: 14 }));
  const subAt = lineAt(scene, 5);
  const sub = useSpring(subAt + 2, { damping: 13 });
  return (
    <Stage>
      <Title s="今日の<g>まとめ</g>" />
      <div style={{ position: "absolute", left: 160, top: 100, width: 1000 }}>
        {pts.map((p, i) => (
          <div key={p} style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 16, opacity: 0.25 + sp[i] * 0.75, transform: `translateX(${(1 - sp[i]) * 30}px)` }}>
            <div style={{ width: 56, height: 56, borderRadius: 28, background: GRAD, display: "flex", alignItems: "center", justifyContent: "center", ...text(28, C.white), flexShrink: 0 }}>{i + 1}</div>
            <div style={{ ...text(40, C.ink), whiteSpace: "nowrap" }}>
              <Marker on={sp[i]}>{p}</Marker>
            </div>
          </div>
        ))}
      </div>
      {frame >= subAt ? (
        <div style={{ position: "absolute", left: 0, top: 470, width: STAGE.width, display: "flex", justifyContent: "center", opacity: sub, transform: `translateY(${(1 - sub) * 30}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, background: C.deep, borderRadius: 24, padding: "18px 40px 22px", boxShadow: SHADOW }}>
            <div style={{ width: 50, height: 36, borderRadius: 10, background: "#ff3b3b", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: 0, height: 0, borderTop: "9px solid transparent", borderBottom: "9px solid transparent", borderLeft: `15px solid ${C.white}`, marginLeft: 3 }} />
            </div>
            <div style={text(44, C.white)}>チャンネル登録で AI の使い方をもっと</div>
          </div>
        </div>
      ) : null}
    </Stage>
  );
};

export const SCENES: Record<Scene["type"], React.FC<{ scene: S }>> = {
  hook: HookScene,
  agenda: AgendaScene,
  compare: CompareScene,
  predict: PredictScene,
  cards: CardsScene,
  services: ServicesScene,
  cautions: CautionsScene,
  chat: ChatScene,
  myths: MythsScene,
  steps: StepsScene,
  future: FutureScene,
  summary: SummaryScene,
};
