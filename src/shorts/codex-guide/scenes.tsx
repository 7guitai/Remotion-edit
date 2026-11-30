import React from "react";
import { Img, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AppIcon, Pill, useRise, useSpring } from "../common/parts";
import { ShotFrame } from "../common/ShotFrame";
import { TimedScene } from "../common/timeline";
import { ASSET, C, CHAPTERS, GRAD, MONO, Scene, SHADOW, SHOTS, text } from "./theme";

type S = TimedScene<Scene>;

// ステージ（横動画：左右にキャラ、下にテロップ）
export const STAGE = { left: 300, top: 125, width: 1320, height: 680 };

// シーン内の i 番目のセリフの開始フレーム（範囲外なら最後のセリフ）
const lineAt = (scene: S, i: number) => scene.lines[Math.min(i, scene.lines.length - 1)].from;

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => <div style={{ position: "absolute", ...STAGE }}>{children}</div>;

const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: C.white, borderRadius: 26, boxShadow: SHADOW, ...style }}>{children}</div>
);

const G: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: C.green }}>{children}</span>;

// "<g>強調</g>" を緑にする見出し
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

const ImageTag: React.FC<{ dark?: boolean }> = ({ dark }) => (
  <div
    style={{
      position: "absolute",
      right: 16,
      top: 14,
      ...text(20, dark ? "#cfd8d3" : C.sub, 700),
      background: dark ? "rgba(255,255,255,0.12)" : "rgba(255,255,255,0.9)",
      borderRadius: 8,
      padding: "2px 10px 4px",
    }}
  >
    イメージ
  </div>
);

// ---------------- アイコン（シンプルな SVG） ----------------

const ICONS: Record<string, React.ReactNode> = {
  terminal: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <rect x="2" y="4" width="20" height="16" rx="3" fill={C.term} />
      <path d="M6 9l3 3-3 3M11 15h6" stroke={C.light} strokeWidth="2" fill="none" strokeLinecap="round" />
    </svg>
  ),
  editor: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <rect x="2" y="3" width="20" height="18" rx="3" fill="#2b6fd6" />
      <path d="M9 8l-3 4 3 4M15 8l3 4-3 4" stroke="#fff" strokeWidth="2" fill="none" strokeLinecap="round" />
    </svg>
  ),
  app: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <rect x="2" y="4" width="20" height="16" rx="3" fill={C.green} />
      <rect x="2" y="4" width="20" height="4" rx="2" fill="#23885a" />
      <circle cx="5" cy="6" r="0.9" fill="#fff" />
      <circle cx="7.6" cy="6" r="0.9" fill="#fff" />
    </svg>
  ),
  cloud: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <path d="M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.1 9.1 4.5 4.5 0 0 0 7 18z" fill="#6aa9e8" />
    </svg>
  ),
  image: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <rect x="3" y="5" width="18" height="14" rx="2" fill="#5aa7d8" />
      <circle cx="9" cy="10" r="2" fill="#fff" />
      <path d="M4 18l5-5 4 4 3-3 4 4" stroke="#fff" strokeWidth="2" fill="none" />
    </svg>
  ),
  search: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <circle cx="10.5" cy="10.5" r="6" fill="none" stroke={C.green} strokeWidth="2.6" />
      <path d="M15 15l5 5" stroke={C.green} strokeWidth="2.6" strokeLinecap="round" />
    </svg>
  ),
  resume: (
    <svg width={64} height={64} viewBox="0 0 24 24">
      <path d="M12 4a8 8 0 1 1-7.4 5" stroke="#e0a63a" strokeWidth="2.6" fill="none" strokeLinecap="round" />
      <path d="M4 4v5h5" stroke="#e0a63a" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
};

// ---------------- オープニング ----------------

export const HookScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const ansAt = lineAt(scene, 1);
  const promAt = lineAt(scene, 3);
  const img = useRise(0, 50);
  const z = interpolate(frame, [0, 300], [1, 1.1]);
  const a = useSpring(ansAt + 2, { damping: 14 });
  const showPromise = frame >= promAt;
  // フックは条件分岐の外で呼ぶ（呼ぶ回数をフレームごとに変えない）
  const promTitle = useSpring(promAt);
  const promS = (scene.promises ?? []).map((_, i) => useSpring(promAt + 8 + i * 8, { damping: 13 }));
  const dim = interpolate(frame, [promAt, promAt + 10], [1, 0.25], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 60, top: 0, width: 1200, height: 560, borderRadius: 24, overflow: "hidden", boxShadow: SHADOW, opacity: (img.opacity as number) * dim, transform: img.transform }}>
        <Img src={ASSET("media/splash.png")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})` }} />
        <div style={{ position: "absolute", left: 16, bottom: 14 }}>
          <Pill bg="rgba(18,22,20,0.8)" color={C.light} size={22}>
            Codex CLI（公式リポジトリの画面）
          </Pill>
        </div>
      </div>
      {frame >= ansAt && !showPromise ? (
        <div style={{ position: "absolute", left: 0, top: 440, width: STAGE.width, display: "flex", justifyContent: "center", opacity: a, transform: `translateY(${(1 - a) * 40}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 26, background: C.deep, borderRadius: 28, padding: "22px 50px 26px", boxShadow: SHADOW, borderBottom: `6px solid ${C.mint}` }}>
            <AppIcon icon="openai" color="#000" size={96} />
            <div>
              <div style={text(26, C.light, 700)}>OpenAI のコーディングエージェント</div>
              <div style={{ ...text(84, C.white), lineHeight: 1.05 }}>Codex</div>
            </div>
          </div>
        </div>
      ) : null}
      {showPromise ? (
        <div style={{ position: "absolute", left: 0, top: 60, width: STAGE.width, textAlign: "center" }}>
          <div style={{ ...text(60, C.ink), opacity: promTitle }}>
            この動画で<G>わかること</G>
          </div>
          <div style={{ display: "flex", justifyContent: "center", gap: 24, marginTop: 50 }}>
            {(scene.promises ?? []).map((p, i) => {
              const s = promS[i];
              return (
                <Card key={p} style={{ width: 280, padding: "34px 0 38px", opacity: s, transform: `translateY(${(1 - s) * 30}px)` }}>
                  <div style={text(30, C.green)}>{String(i + 1).padStart(2, "0")}</div>
                  <div style={{ ...text(36, C.ink), marginTop: 6, whiteSpace: "nowrap" }}>{p}</div>
                </Card>
              );
            })}
          </div>
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------- 目次 ----------------

export const AgendaScene: React.FC<{ scene: S }> = ({ scene }) => {
  const list = CHAPTERS.slice(1); // オープニング以外
  const span = Math.max(30, lineAt(scene, 1) + scene.lines[scene.lines.length - 1].duration - 10);
  const cols = 2;
  const per = Math.ceil(list.length / cols);
  return (
    <Stage>
      <Title s="今日の<g>目次</g>" />
      <div style={{ position: "absolute", left: 120, top: 100, width: 1080, display: "flex", gap: 40 }}>
        {new Array(cols).fill(0).map((_, c) => (
          <div key={c} style={{ flex: 1 }}>
            {list.slice(c * per, (c + 1) * per).map((ch, j) => {
              const i = c * per + j;
              const s = useSpring(4 + (span * i) / list.length, { damping: 16 });
              return (
                <div
                  key={ch}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 18,
                    padding: "12px 22px",
                    marginBottom: 12,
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
        ))}
      </div>
    </Stage>
  );
};

// ---------------- 左右比較 ----------------

export const CompareScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const rAt = lineAt(scene, scene.rightAt ?? 1) + (scene.rightFrac ? scene.lines[scene.rightAt ?? 1].duration * scene.rightFrac : 0);
  const cols = [scene.left!, scene.right!];
  const colColor = (c: string) => (c === "green" ? C.green : c === "red" ? C.red : C.gray);
  return (
    <Stage>
      {scene.title ? <Title s={scene.title} /> : null}
      <div style={{ position: "absolute", left: 30, top: scene.title ? 100 : 20, width: 1260, display: "flex", gap: 30, alignItems: "flex-start" }}>
        {cols.map((col, ci) => {
          const base = useSpring(ci * 6);
          const on = ci === 0 ? 1 : useSpring(rAt);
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
                  const p = useSpring((ci === 0 ? 8 : rAt + 4) + i * 8);
                  return (
                    <div
                      key={item}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 16,
                        padding: "22px 0",
                        borderBottom: i < col.items.length - 1 ? `2px solid ${C.line}` : undefined,
                        opacity: ci === 1 && frame < rAt ? 0.3 : 0.3 + p * 0.7,
                      }}
                    >
                      <span style={text(36, colColor(col.color))}>{col.color === "green" ? "◎" : "・"}</span>
                      <span style={{ ...text(36, C.ink), whiteSpace: "nowrap" }}>{item}</span>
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

// ---------------- カード並び（使える場所・機能・コマンド・コツ） ----------------

export const CardsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const items = scene.items ?? [];
  const cols = scene.cols ?? 4;
  const rows = Math.ceil(items.length / cols);
  const gap = 22;
  const w = (1260 - gap * (cols - 1)) / cols;
  const compact = rows > 1;
  return (
    <Stage>
      {scene.title ? <Title s={scene.title} /> : null}
      <div style={{ position: "absolute", left: 30, top: rows > 1 ? 110 : 150, width: 1260, display: "flex", flexWrap: "wrap", gap }}>
        {items.map((it, i) => {
          const at = lineAt(scene, it.at);
          const base = useSpring(4 + i * 3);
          const on = useSpring(at + 2, { damping: 14 });
          // 同じセリフで2つ出すときは少しずらす
          const sameIdx = items.filter((x, j) => j < i && x.at === it.at).length;
          const on2 = useSpring(at + 2 + sameIdx * 14, { damping: 14 });
          const lit = sameIdx ? on2 : on;
          const active = frame >= at;
          return (
            <Card
              key={it.title}
              style={{
                width: w,
                padding: scene.numbered ? "26px 6px 28px" : compact ? "22px 18px 24px" : "32px 18px 34px",
                textAlign: "center",
                opacity: base * (0.4 + lit * 0.6),
                transform: `translateY(${(1 - base) * 30 - lit * 8}px)`,
                border: `4px solid ${active && lit > 0.5 ? C.green : C.white}`,
              }}
            >
              {scene.numbered ? (
                <div style={{ width: 64, height: 64, margin: "0 auto", borderRadius: 32, background: GRAD, display: "flex", alignItems: "center", justifyContent: "center", ...text(32, C.white) }}>
                  {i + 1}
                </div>
              ) : it.icon && ICONS[it.icon] ? (
                <div style={{ display: "flex", justifyContent: "center" }}>{ICONS[it.icon]}</div>
              ) : null}
              {it.kicker ? <div style={{ ...text(24, C.sub, 700), marginTop: 12 }}>{it.kicker}</div> : null}
              <div
                style={{
                  ...(scene.mono ? { fontFamily: MONO, fontWeight: 700, fontSize: 40, color: C.ink, lineHeight: 1.3 } : text(scene.numbered ? 26 : 42, C.ink)),
                  marginTop: scene.numbered ? 14 : 6,
                  whiteSpace: scene.numbered ? "normal" : "nowrap",
                  minHeight: scene.numbered ? 76 : undefined,
                }}
              >
                {it.title}
              </div>
              {it.sub ? <div style={{ ...text(compact ? 22 : 24, C.green, 700), marginTop: 8, whiteSpace: scene.numbered ? "normal" : "nowrap" }}>{it.sub}</div> : null}
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- ターミナル（インストール・自動化） ----------------

export const TerminalScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const r = useRise(0, 40);
  const tl = scene.termLines ?? [];
  return (
    <Stage>
      {scene.title ? <Title s={scene.title} /> : null}
      <div style={{ position: "absolute", left: 20, top: 100, width: 800, height: 540, borderRadius: 18, overflow: "hidden", background: C.term, boxShadow: SHADOW, display: "flex", flexDirection: "column", ...r }}>
        <div style={{ height: 44, display: "flex", alignItems: "center", gap: 9, padding: "0 16px", background: "#1c211e" }}>
          {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
            <div key={c} style={{ width: 13, height: 13, borderRadius: 7, background: c }} />
          ))}
          <div style={{ marginLeft: 12, ...text(20, "#9aa7a0", 700) }}>{scene.window}</div>
        </div>
        <div style={{ padding: "20px 24px", fontFamily: MONO, fontSize: 21, color: "#e3ebe6", lineHeight: 1.7 }}>
          {tl.map((l, i) => {
            const at = lineAt(scene, l.at);
            if (frame < at) return null;
            const sameIdx = tl.filter((x, j) => j < i && x.at === l.at).length;
            const start = at + 4 + sameIdx * 10;
            const n = Math.max(0, Math.floor((frame - start) * 2.2));
            const shown = l.t.slice(0, n);
            if (frame < start) return null;
            const color = l.c === "comment" ? "#7f8f86" : l.c === "accent" ? C.light : "#e3ebe6";
            return (
              <div key={i} style={{ color, minHeight: 38, whiteSpace: "pre" }}>
                {shown}
              </div>
            );
          })}
          <span style={{ color: C.light }}>{frame % 20 < 10 ? "▌" : " "}</span>
        </div>
      </div>
      <div style={{ position: "absolute", left: 850, top: 100, width: 450 }}>
        {(scene.side ?? []).map((sd, i) => {
          const at = lineAt(scene, sd.at);
          const s = useSpring(at + 2, { damping: 14 });
          const base = useSpring(6 + i * 4);
          return (
            <Card
              key={sd.title}
              style={{
                padding: "22px 26px",
                marginBottom: 18,
                opacity: base * (0.35 + s * 0.65),
                transform: `translateX(${(1 - base) * 30}px)`,
                border: `4px solid ${frame >= at ? C.green : C.white}`,
              }}
            >
              <div style={{ ...text(32, C.ink), whiteSpace: "nowrap" }}>{sd.title}</div>
              <div style={{ ...text(24, C.sub, 700), marginTop: 6 }}>{sd.body}</div>
            </Card>
          );
        })}
      </div>
    </Stage>
  );
};

// ---------------- 実際の画面（公式スクリーンショットを順にズーム） ----------------

const IMG_W = 1898;
const IMG_H = 1190;
const FULL = { x: 160, y: 180, w: 1560, h: 880 };

export const SplashScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const steps = scene.steps ?? [];
  const keys = [{ at: 0, box: FULL, label: "" }, ...steps.map((s) => ({ at: lineAt(scene, s.at), box: { x: s.box[0], y: s.box[1], w: s.box[2], h: s.box[3] }, label: s.label }))];
  // 最後のセリフ（感想）で全体に戻す
  keys.push({ at: lineAt(scene, scene.lines.length - 1), box: FULL, label: "" });
  let k = 0;
  keys.forEach((kk, i) => {
    if (frame >= kk.at) k = i;
  });
  const prev = keys[Math.max(0, k - 1)].box;
  const cur = keys[k].box;
  const t = k === 0 ? 1 : spring({ frame: frame - keys[k].at, fps, config: { damping: 200, stiffness: 50 } });
  const lerp = (a: number, b: number) => a + (b - a) * t;
  const view = { x: lerp(prev.x, cur.x), y: lerp(prev.y, cur.y), w: lerp(prev.w, cur.w), h: lerp(prev.h, cur.h) };
  const BOX_W = 1180;
  const BOX_H = 590;
  const scale = Math.min(BOX_W / view.w, BOX_H / view.h);
  const cx = view.x + view.w / 2;
  const cy = view.y + view.h / 2;
  const label = keys[k].label;
  const lab = useSpring(keys[k].at + 4, { damping: 14 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 70, top: 0, width: BOX_W, height: BOX_H, borderRadius: 24, overflow: "hidden", background: "#6b67b0", boxShadow: SHADOW }}>
        <Img src={ASSET("media/splash.png")} style={{ position: "absolute", width: IMG_W * scale, height: IMG_H * scale, left: BOX_W / 2 - cx * scale, top: BOX_H / 2 - cy * scale }} />
        {label ? (
          <div
            style={{
              position: "absolute",
              left: BOX_W / 2 - (view.w / 2) * scale + 6,
              top: BOX_H / 2 - (view.h / 2) * scale + 6,
              width: view.w * scale - 12,
              height: view.h * scale - 12,
              border: `5px solid ${C.mint}`,
              borderRadius: 16,
              opacity: t,
            }}
          />
        ) : null}
      </div>
      <div style={{ position: "absolute", left: 0, top: 615, width: STAGE.width, display: "flex", justifyContent: "center" }}>
        {label ? (
          <div style={{ transform: `scale(${0.9 + lab * 0.1})`, opacity: lab }}>
            <Pill bg={C.deep} color={C.light} size={30}>
              {label}
            </Pill>
          </div>
        ) : (
          <Pill bg={C.white} color={C.sub} size={24} style={{ boxShadow: SHADOW }}>
            画面：Codex 公式リポジトリ（openai/codex・Apache-2.0）
          </Pill>
        )}
      </div>
    </Stage>
  );
};

// ---------------- 安全な任せ方 ----------------

const MODES = [
  { t: "読み取りのみ", code: "read-only", s: "ファイルを書き換えない", c: "#6aa9e8" },
  { t: "作業フォルダ内", code: "workspace-write", s: "Git フォルダでの基本", c: C.green },
  { t: "フルアクセス", code: "danger-full-access", s: "制限なし（非推奨）", c: C.red },
];

export const SafetyScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l2 = lineAt(scene, 2);
  const l3 = lineAt(scene, 3);
  const l4 = lineAt(scene, 4);
  const l5 = lineAt(scene, 5);
  const l6 = lineAt(scene, 6);
  // 説明に合わせて強調するモード
  const pos = frame < l2 ? -1 : frame < l3 ? 0 : frame < l4 ? 1 : frame < l5 ? 2 : frame < l6 ? -1 : 1;
  const box = useSpring(lineAt(scene, 1) + 2, { damping: 16 });
  const net = useSpring(l5 + 2, { damping: 14 });
  return (
    <Stage>
      <Title s="<g>サンドボックス</g>で、できる範囲を決める" />
      <div style={{ position: "absolute", left: 30, top: 110, width: 1260, display: "flex", gap: 24, opacity: box, transform: `translateY(${(1 - box) * 40}px)` }}>
        {MODES.map((m, i) => {
          const on = pos === i;
          return (
            <Card
              key={m.code}
              style={{
                flex: 1,
                padding: "30px 20px 30px",
                textAlign: "center",
                border: `5px solid ${on ? m.c : C.white}`,
                transform: `scale(${on ? 1.04 : 1})`,
                opacity: pos === -1 || on ? 1 : 0.45,
              }}
            >
              <div style={{ width: 120, height: 120, margin: "0 auto", borderRadius: 24, border: `6px ${i === 2 ? "dashed" : "solid"} ${m.c}`, position: "relative", background: i === 2 ? "transparent" : `${m.c}18` }}>
                <div style={{ position: "absolute", left: 38, top: 38, width: 32, height: 32, borderRadius: 8, background: m.c, transform: i === 2 ? "translate(56px,-50px)" : i === 1 ? `translate(${Math.sin(frame / 10) * 20}px,${Math.cos(frame / 10) * 20}px)` : "none" }} />
              </div>
              <div style={{ ...text(40, C.ink), marginTop: 18, whiteSpace: "nowrap" }}>{m.t}</div>
              <div style={{ fontFamily: MONO, fontSize: 22, color: C.sub, marginTop: 4 }}>{m.code}</div>
              <div style={{ ...text(26, i === 2 ? C.red : C.green, 700), marginTop: 10 }}>{m.s}</div>
            </Card>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 0, top: 540, width: STAGE.width, display: "flex", justifyContent: "center", opacity: net, transform: `translateY(${(1 - net) * 20}px)` }}>
        <Card style={{ display: "flex", alignItems: "center", gap: 18, padding: "16px 34px" }}>
          <svg width={44} height={44} viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="9" fill="none" stroke={C.gray} strokeWidth="2" />
            <path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" stroke={C.gray} strokeWidth="1.6" fill="none" />
            <path d="M4 4l16 16" stroke={C.red} strokeWidth="2.6" strokeLinecap="round" />
          </svg>
          <div style={text(32, C.ink)}>ネット接続は<G>最初オフ</G>（必要なときだけオン）</div>
        </Card>
      </div>
    </Stage>
  );
};

// ---------------- AGENTS.md ----------------

const LEVELS = [
  { path: "~/.codex/AGENTS.md", t: "全体（自分のルール）", at: 4 },
  { path: "リポジトリ/AGENTS.md", t: "プロジェクトのルール", at: 4 },
  { path: "services/payments/AGENTS.md", t: "そのフォルダだけのルール", at: 4 },
];

export const AgentsMdScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l2 = lineAt(scene, 2);
  const l4 = lineAt(scene, 4);
  const showTree = frame >= l4;
  const t1 = useSpring(l4 + 2, { damping: 16 });
  const r = useRise(0, 40);
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 0, ...r }}>
        <ShotFrame
          src={ASSET("shots/agentsmd.png")}
          meta={SHOTS.agentsmd}
          focus={frame >= l2 ? "## Repository expectations" : undefined}
          width={720}
          height={560}
          zoomAt={l2}
          highlightAt={l2 + 6}
          zoomScale={3.4}
          color={C.green}
          label="公式ドキュメント"
          labelColor={C.deep}
        />
      </div>
      <div style={{ position: "absolute", left: 750, top: 0, width: 560 }}>
        <Card style={{ padding: "26px 30px", ...useRise(10, 30) }}>
          <div style={text(26, C.sub, 700)}>AGENTS.md とは</div>
          <div style={{ ...text(34, C.ink), marginTop: 8, lineHeight: 1.45 }}>
            Codex が<G>作業の前に読む</G>
            <br />
            プロジェクトのルール
          </div>
          <div style={{ marginTop: 14, display: "flex", gap: 10 }}>
            <Pill bg={C.term} color={C.light} size={26} style={{ fontFamily: MONO }}>
              /init
            </Pill>
            <div style={{ ...text(26, C.ink, 700), alignSelf: "center" }}>でひな形を作れる</div>
          </div>
        </Card>
        <div style={{ marginTop: 20, opacity: showTree ? t1 : 0.25 }}>
          {LEVELS.map((lv, i) => (
            <div key={lv.path} style={{ marginLeft: i * 34, marginBottom: 12, display: "flex", alignItems: "center", gap: 12 }}>
              <div style={{ width: 10, height: 50, borderRadius: 5, background: i === 2 ? C.green : C.mint }} />
              <div style={{ flex: 1, background: C.white, borderRadius: 14, boxShadow: SHADOW, padding: "10px 16px", border: `3px solid ${i === 2 && showTree ? C.green : C.white}` }}>
                <div style={{ fontFamily: MONO, fontSize: 19, color: C.sub, whiteSpace: "nowrap" }}>{lv.path}</div>
                <div style={{ ...text(24, C.ink), whiteSpace: "nowrap" }}>{lv.t}</div>
              </div>
            </div>
          ))}
          <div style={{ ...text(24, C.green), textAlign: "right", marginTop: 4 }}>↓ 近い場所のルールが優先</div>
        </div>
      </div>
    </Stage>
  );
};

// ---------------- Codex Cloud ----------------

const TASKS = [
  { name: "ログイン画面のバグ修正", speed: 1.0 },
  { name: "テストを追加", speed: 0.75 },
  { name: "README を更新", speed: 1.35 },
  { name: "依存パッケージの更新", speed: 0.6 },
];

export const CloudScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const par = lineAt(scene, 3);
  const sleep = lineAt(scene, 4);
  const pr = lineAt(scene, 5);
  const cloud = useSpring(2, { damping: 14 });
  const moon = useSpring(sleep + 2, { damping: 12 });
  const prS = useSpring(pr + 4, { damping: 12 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 160, top: 0, width: 1000, transform: `scale(${0.9 + cloud * 0.1})`, opacity: cloud }}>
        <div style={{ position: "relative", height: 170, borderRadius: 90, background: `linear-gradient(180deg, #ffffff, ${C.pale})`, boxShadow: SHADOW, display: "flex", alignItems: "center", justifyContent: "center", gap: 22 }}>
          {ICONS.cloud}
          <div>
            <div style={{ ...text(50, C.ink), lineHeight: 1.1 }}>Codex Cloud</div>
            <div style={text(26, C.green, 700)}>{frame >= l1 ? "GitHub のリポジトリをつないで、クラウドの環境で作業" : "時間のかかる作業を任せる"}</div>
          </div>
          <ImageTag />
        </div>
      </div>
      <div style={{ position: "absolute", left: 60, top: 210, width: 1200, display: "flex", flexWrap: "wrap", gap: 18 }}>
        {TASKS.map((task, i) => {
          const showAt = i === 0 ? l1 + 10 : par + 2 + (i - 1) * 8;
          const s = useSpring(showAt, { damping: 14 });
          const p = Math.min(1, Math.max(0, ((frame - showAt) / 160) * task.speed));
          const done = p >= 1;
          return (
            <Card key={task.name} style={{ width: 591, padding: "18px 24px", opacity: s, transform: `translateY(${(1 - s) * 30}px)` }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div style={{ ...text(30, C.ink), whiteSpace: "nowrap" }}>{task.name}</div>
                <Pill bg={done ? C.green : C.pale} color={done ? C.white : C.green} size={22}>
                  {done ? "✓ 完了" : "作業中"}
                </Pill>
              </div>
              <div style={{ marginTop: 12, height: 12, borderRadius: 6, background: C.line, overflow: "hidden" }}>
                <div style={{ width: `${p * 100}%`, height: "100%", background: GRAD }} />
              </div>
            </Card>
          );
        })}
      </div>
      {frame >= sleep ? (
        <div style={{ position: "absolute", left: 60, top: 470, opacity: moon, transform: `translateY(${(1 - moon) * 20}px)` }}>
          <Card style={{ display: "flex", alignItems: "center", gap: 16, padding: "16px 28px" }}>
            <svg width={44} height={44} viewBox="0 0 24 24">
              <path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="#e0a63a" />
            </svg>
            <div style={text(30, C.ink)}>パソコンがスリープ中でも進む</div>
          </Card>
        </div>
      ) : null}
      {frame >= pr ? (
        <div style={{ position: "absolute", left: 720, top: 470, opacity: prS, transform: `translateY(${(1 - prS) * 20}px)` }}>
          <Card style={{ display: "flex", alignItems: "center", gap: 16, padding: "16px 28px", border: `4px solid ${C.green}` }}>
            <svg width={44} height={44} viewBox="0 0 24 24">
              <circle cx="6" cy="6" r="2.5" fill="none" stroke={C.green} strokeWidth="2" />
              <circle cx="6" cy="18" r="2.5" fill="none" stroke={C.green} strokeWidth="2" />
              <circle cx="18" cy="18" r="2.5" fill="none" stroke={C.green} strokeWidth="2" />
              <path d="M6 8.5v7M18 15.5V10a3 3 0 0 0-3-3h-4" stroke={C.green} strokeWidth="2" fill="none" />
            </svg>
            <div style={text(30, C.ink)}>確認してプルリクエストへ</div>
          </Card>
        </div>
      ) : null}
    </Stage>
  );
};

// ---------------- GitHub コードレビュー ----------------

export const ReviewScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const l2 = lineAt(scene, 2);
  const l3 = lineAt(scene, 3);
  const r = useRise(0, 40);
  const cm = useSpring(l1 + 6, { damping: 14 });
  const rv = useSpring(l2 + 6, { damping: 14 });
  const typed = "@codex review".slice(0, Math.max(0, Math.floor((frame - l1 - 8) / 2)));
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 0, ...r }}>
        <ShotFrame
          src={ASSET("shots/review.png")}
          meta={SHOTS.review}
          focus={frame >= l3 ? "P0 と P1" : undefined}
          width={700}
          height={600}
          zoomAt={l3}
          highlightAt={l3 + 6}
          zoomScale={1.5}
          color={C.green}
          label="公式ドキュメント"
          labelColor={C.deep}
        />
      </div>
      {/* プルリクエストのコメント欄（イメージ） */}
      <div style={{ position: "absolute", left: 730, top: 0, width: 580 }}>
        <Card style={{ padding: "20px 24px", opacity: cm, transform: `translateY(${(1 - cm) * 30}px)` }}>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <div style={text(24, C.sub, 700)}>Pull Request #128 のコメント</div>
            <div style={text(18, C.sub, 700)}>イメージ</div>
          </div>
          <div style={{ marginTop: 12, border: `2px solid ${C.line}`, borderRadius: 12, padding: "14px 18px", fontFamily: MONO, fontSize: 30, color: "#2563c9", minHeight: 40 }}>
            {typed}
            <span style={{ color: C.ink }}>{frame % 20 < 10 && typed.length < 13 ? "▌" : ""}</span>
          </div>
        </Card>
        <Card style={{ padding: "20px 24px", marginTop: 20, opacity: rv, transform: `translateY(${(1 - rv) * 30}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <AppIcon icon="openai" color="#000" size={44} />
            <div style={text(26, C.ink)}>Codex がレビューを投稿</div>
          </div>
          {[
            { tag: "P1", t: "エラー時に処理が止まらない", c: "#e0a63a" },
            { tag: "P0", t: "認証チェックが抜けている", c: C.red },
          ].map((f, i) => {
            const s = useSpring(l2 + 16 + i * 10);
            return (
              <div key={f.tag} style={{ display: "flex", alignItems: "center", gap: 12, marginTop: 14, opacity: s }}>
                <div style={{ background: f.c, color: C.white, ...text(22, C.white), padding: "2px 12px 4px", borderRadius: 8 }}>{f.tag}</div>
                <div style={{ ...text(26, C.ink, 700), whiteSpace: "nowrap" }}>{f.t}</div>
              </div>
            );
          })}
        </Card>
        <div style={{ ...text(24, C.green), marginTop: 18, opacity: useSpring(l3 + 4) }}>重要度の高い問題（P0・P1）だけを指摘</div>
      </div>
    </Stage>
  );
};

// ---------------- 料金 ----------------

const PLANS = [
  { name: "無料", price: "$0", note: "軽く試せる", cloud: false, at: 2 },
  { name: "Go", price: "$8", note: "ちょっとした作業に", cloud: false, at: 2 },
  { name: "Plus", price: "$20", note: "CLI・IDE・Cloud", cloud: true, at: 3 },
  { name: "Pro", price: "$100〜", note: "たっぷり使う人に", cloud: true, at: 4 },
];

export const PriceScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const l2 = lineAt(scene, 2);
  const l3 = lineAt(scene, 3);
  const l5 = lineAt(scene, 5);
  const r = useRise(0, 40);
  const shot = frame < l2 ? "pricing" : "pricing_plans";
  const focus = frame < l2 ? (frame >= l1 ? "ChatGPT Work と Codex は" : undefined) : frame < l3 ? "短時間のコーディングタスク" : "週に数回";
  const limit = useSpring(l5 + 2, { damping: 14 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 0, ...r }}>
        <ShotFrame
          src={ASSET(`shots/${shot}.png`)}
          meta={SHOTS[shot]}
          focus={focus}
          width={740}
          height={600}
          zoomAt={frame < l2 ? l1 : l2}
          highlightAt={frame < l2 ? l1 + 6 : frame < l3 ? l2 + 6 : l3 + 6}
          zoomScale={frame < l2 ? 1.3 : 2.4}
          color={C.green}
          label="公式の料金ページ"
          labelColor={C.deep}
        />
      </div>
      <div style={{ position: "absolute", left: 770, top: 0, width: 550 }}>
        <Card style={{ padding: "16px 26px" }}>
          <div style={{ ...text(26, C.sub, 700), padding: "6px 0 10px" }}>Codex は ChatGPT の各プランに含まれる</div>
          {PLANS.map((p, i) => {
            const at = lineAt(scene, p.at);
            const hi = frame >= at && frame < lineAt(scene, p.at + 1) + (p.at === 4 ? 0 : 0) && frame < l5;
            const s = useSpring(10 + i * 6);
            return (
              <div
                key={p.name}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 14,
                  padding: "14px 14px",
                  borderRadius: 14,
                  marginBottom: 6,
                  background: hi ? C.pale : "transparent",
                  border: `3px solid ${hi ? C.green : "transparent"}`,
                  opacity: s,
                }}
              >
                <div style={{ ...text(34, C.ink), width: 90 }}>{p.name}</div>
                <div style={{ ...text(38, C.green), width: 140 }}>{p.price}</div>
                <div style={{ flex: 1 }}>
                  <div style={{ ...text(24, C.ink, 700), whiteSpace: "nowrap" }}>{p.note}</div>
                  <div style={{ ...text(20, p.cloud ? C.green : C.gray, 700) }}>Codex Cloud {p.cloud ? "○" : "×"}</div>
                </div>
              </div>
            );
          })}
          <div style={{ ...text(20, C.sub, 700), padding: "6px 0 4px" }}>※ 月額・2026年11月時点</div>
        </Card>
        {frame >= l5 ? (
          <Card style={{ marginTop: 18, padding: "16px 24px", display: "flex", alignItems: "center", gap: 14, opacity: limit, border: `4px solid ${C.green}` }}>
            <Pill bg={C.term} color={C.light} size={26} style={{ fontFamily: MONO }}>
              /status
            </Pill>
            <div style={text(26, C.ink)}>で使用量を確認</div>
          </Card>
        ) : null}
      </div>
    </Stage>
  );
};

// ---------------- まとめ ----------------

export const SummaryScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const head = useSpring(2, { damping: 12 });
  const l1 = lineAt(scene, 1);
  const subAt = lineAt(scene, 2);
  const tryS = useSpring(l1 + 2, { damping: 13 });
  const sub = useSpring(subAt + 2, { damping: 13 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 30, width: STAGE.width, textAlign: "center", opacity: head, transform: `scale(${0.92 + head * 0.08})` }}>
        <div style={text(40, C.sub)}>Codex は「書く」だけじゃない</div>
        <div style={{ ...text(100, C.ink), marginTop: 6, whiteSpace: "nowrap" }}>
          <G>確かめる</G>ところまで
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, top: 280, width: STAGE.width, display: "flex", justifyContent: "center", gap: 18, opacity: head }}>
        {["読む", "書く", "テスト", "レビュー"].map((t, i) => (
          <Pill key={t} bg={i === 2 ? C.green : C.white} color={i === 2 ? C.white : C.ink} size={34} style={{ boxShadow: SHADOW }}>
            {t}
          </Pill>
        ))}
      </div>
      {frame >= l1 ? (
        <div style={{ position: "absolute", left: 0, top: 380, width: STAGE.width, display: "flex", justifyContent: "center", opacity: tryS }}>
          <div style={text(34, C.ink)}>
            まずは<G>無料プラン</G>で、<G>小さな作業</G>から
          </div>
        </div>
      ) : null}
      {frame >= subAt ? (
        <div style={{ position: "absolute", left: 0, top: 470, width: STAGE.width, display: "flex", justifyContent: "center", opacity: sub, transform: `translateY(${(1 - sub) * 30}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, background: C.deep, borderRadius: 24, padding: "18px 40px 22px", boxShadow: SHADOW }}>
            <div style={{ width: 50, height: 36, borderRadius: 10, background: "#ff3b3b", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: 0, height: 0, borderTop: "9px solid transparent", borderBottom: "9px solid transparent", borderLeft: `15px solid ${C.white}`, marginLeft: 3 }} />
            </div>
            <div style={text(44, C.white)}>高評価・チャンネル登録よろしく</div>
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
  cards: CardsScene,
  terminal: TerminalScene,
  splash: SplashScene,
  safety: SafetyScene,
  agentsmd: AgentsMdScene,
  cloud: CloudScene,
  review: ReviewScene,
  price: PriceScene,
  summary: SummaryScene,
};
