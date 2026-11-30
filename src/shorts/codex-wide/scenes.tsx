import React from "react";
import { Img, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AppIcon, Pill, Sfx, useRise, useSpring } from "../common/parts";
import { ShotFrame } from "../common/ShotFrame";
import { TimedScene } from "../common/timeline";
import { ASSET, C, GRAD, MONO, Scene, SHADOW, SHOTS, text } from "./theme";

type S = TimedScene<Scene>;

// 中央のステージ（横動画：左右にキャラ、下にテロップ）
export const STAGE = { left: 300, top: 125, width: 1320, height: 680 };

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "absolute", ...STAGE }}>{children}</div>
);

const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: C.white, borderRadius: 26, boxShadow: SHADOW, ...style }}>{children}</div>
);

const Title: React.FC<{ children: React.ReactNode; sub?: string }> = ({ children, sub }) => {
  const r = useRise(0, 24);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: STAGE.width, textAlign: "center", ...r }}>
      {sub ? <div style={text(26, C.green)}>{sub}</div> : null}
      <div style={{ ...text(54, C.ink), whiteSpace: "nowrap" }}>{children}</div>
    </div>
  );
};

const G: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: C.green }}>{children}</span>;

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

// ターミナル風の枠
const Terminal: React.FC<{ width: number; height: number; title: string; children: React.ReactNode }> = ({ width, height, title, children }) => (
  <div style={{ width, height, borderRadius: 18, overflow: "hidden", background: C.term, boxShadow: SHADOW, display: "flex", flexDirection: "column" }}>
    <div style={{ height: 44, display: "flex", alignItems: "center", gap: 9, padding: "0 16px", background: "#1c211e" }}>
      {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
        <div key={c} style={{ width: 13, height: 13, borderRadius: 7, background: c }} />
      ))}
      <div style={{ marginLeft: 12, ...text(20, "#9aa7a0", 700) }}>{title}</div>
    </div>
    <div style={{ position: "relative", flex: 1, padding: "20px 26px", fontFamily: MONO, fontSize: 26, color: "#e3ebe6", lineHeight: 1.55 }}>{children}</div>
  </div>
);

// ---------------- 1. つかみ ----------------

export const HookScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const ansAt = scene.lines[1].from;
  const img = useRise(0, 50);
  const z = interpolate(frame, [0, 200], [1, 1.08]);
  const q = useSpring(10, { damping: 14 });
  const a = useSpring(ansAt + 2, { damping: 14 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 60, top: 0, width: 1200, height: 560, borderRadius: 24, overflow: "hidden", boxShadow: SHADOW, ...img }}>
        <Img src={ASSET("media/splash.png")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})` }} />
        <div style={{ position: "absolute", left: 16, bottom: 14 }}>
          <Pill bg="rgba(18,22,20,0.8)" color={C.light} size={22}>
            Codex CLI（公式リポジトリの画面）
          </Pill>
        </div>
      </div>
      {frame < ansAt + 4 ? (
        <div style={{ position: "absolute", left: 0, top: 470, width: STAGE.width, display: "flex", justifyContent: "center", opacity: q * (frame < ansAt ? 1 : 0.3) }}>
          <Card style={{ padding: "22px 44px 26px", transform: `scale(${0.92 + q * 0.08})` }}>
            <div style={{ ...text(56, C.ink), whiteSpace: "nowrap" }}>
              コーディング、<G>AIに丸ごと</G>任せたい？
            </div>
          </Card>
        </div>
      ) : null}
      {frame >= ansAt ? (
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
      <Sfx at={10} name="pop" volume={0.2} />
      <Sfx at={ansAt + 4} name="ding" volume={0.25} />
    </Stage>
  );
};

// ---------------- 2. 悩み：堂々めぐり → Codex の流れ ----------------

const LOOP = ["AIに聞く", "コピペ", "エラー", "また聞く"];
const FLOW = ["依頼", "ファイルを編集", "テスト実行", "完了"];

export const PainScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const at = scene.lines[1].from;
  const active = Math.floor(frame / 14) % LOOP.length;
  const r = useRise(0, 40);
  const flowS = useSpring(at + 2, { damping: 16 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 20, top: 30, width: 600, ...r }}>
        <Card style={{ padding: "26px 30px 34px", height: 560 }}>
          <div style={{ ...text(34, C.red), textAlign: "center" }}>今まで（チャットAI）</div>
          <div style={{ position: "relative", width: 460, height: 420, margin: "10px auto 0" }}>
            <svg width={460} height={420} style={{ position: "absolute", inset: 0 }}>
              <ellipse cx={230} cy={210} rx={150} ry={165} fill="none" stroke="#f1c9cb" strokeWidth={6} strokeDasharray="14 12" strokeDashoffset={-frame * 2} />
            </svg>
            {LOOP.map((l, i) => {
              const ang = (i / LOOP.length) * Math.PI * 2 - Math.PI / 2;
              const on = i === active;
              return (
                <div
                  key={l}
                  style={{
                    position: "absolute",
                    left: 230 + Math.cos(ang) * 150 - 90,
                    top: 210 + Math.sin(ang) * 165 - 34,
                    width: 180,
                    textAlign: "center",
                    padding: "12px 0 14px",
                    borderRadius: 16,
                    background: on ? C.red : C.white,
                    color: on ? C.white : C.ink,
                    border: `3px solid ${on ? C.red : "#f1c9cb"}`,
                    ...text(30, on ? C.white : C.ink),
                    transform: `scale(${on ? 1.06 : 1})`,
                  }}
                >
                  {l}
                </div>
              );
            })}
            <div style={{ position: "absolute", left: 0, top: 188, width: 460, textAlign: "center", ...text(24, C.red) }}>
              <span style={{ display: "inline-block", transform: `rotate(${frame * 3}deg)` }}>↻</span>
            </div>
          </div>
        </Card>
      </div>
      <div style={{ position: "absolute", left: 660, top: 30, width: 640, opacity: frame >= at ? flowS : 0.25, transform: `translateX(${(1 - (frame >= at ? flowS : 0)) * 40}px)` }}>
        <Card style={{ padding: "26px 30px 34px", height: 560, border: `4px solid ${frame >= at ? C.green : C.line}` }}>
          <div style={{ ...text(34, C.green), textAlign: "center" }}>Codex なら</div>
          <div style={{ marginTop: 22 }}>
            {FLOW.map((f, i) => {
              const s = useSpring(at + 6 + i * 10);
              return (
                <div key={f} style={{ display: "flex", alignItems: "center", gap: 18, marginBottom: 16, opacity: frame >= at ? s : 0.4 }}>
                  <div style={{ width: 54, height: 54, borderRadius: 27, background: C.green, display: "flex", alignItems: "center", justifyContent: "center", ...text(28, C.white) }}>
                    {i + 1}
                  </div>
                  <div style={{ flex: 1, padding: "14px 22px", borderRadius: 14, background: C.pale, ...text(34, C.ink) }}>{f}</div>
                </div>
              );
            })}
          </div>
          <div style={{ textAlign: "center", ...text(26, C.sub, 700) }}>ここまで自分でやってくれる</div>
        </Card>
      </div>
      {[0, 10, 20, 30].map((d) => (
        <Sfx key={d} at={at + 6 + d} name="pop" volume={0.18} />
      ))}
    </Stage>
  );
};

// ---------------- 3. Codex とは ----------------

const VERBS = [
  { t: "書く", s: "新しい機能を実装" },
  { t: "直す", s: "バグ修正・リファクタ" },
  { t: "レビュー", s: "変更をチェック" },
];

export const WhatScene: React.FC<{ scene: S }> = ({ scene }) => {
  const at = scene.lines[1].from;
  const dur = scene.lines[1].duration;
  const logo = useSpring(2, { damping: 11 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 40, width: STAGE.width, display: "flex", justifyContent: "center", alignItems: "center", gap: 30 }}>
        <div style={{ transform: `scale(${logo})` }}>
          <AppIcon icon="openai" color="#000" size={150} />
        </div>
        <div style={{ opacity: logo }}>
          <div style={text(32, C.sub, 700)}>OpenAI の</div>
          <div style={{ ...text(84, C.ink), lineHeight: 1.05, whiteSpace: "nowrap" }}>
            <G>コーディングエージェント</G>
          </div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 40, top: 300, width: 1240, display: "flex", gap: 30 }}>
        {VERBS.map((v, i) => {
          const r = useRise(at + 20 + (dur * 0.6 * i) / VERBS.length, 40);
          return (
            <Card key={v.t} style={{ flex: 1, padding: "30px 0 34px", textAlign: "center", ...r }}>
              <div style={text(64, C.green)}>{v.t}</div>
              <div style={{ ...text(28, C.sub, 700), marginTop: 8 }}>{v.s}</div>
            </Card>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 0, top: 560, width: STAGE.width, textAlign: "center", ...text(24, C.sub, 700) }}>
        出典：OpenAI ヘルプセンター「Codex, OpenAI's coding agent that helps you write, review, and ship code.」
      </div>
      {VERBS.map((_, i) => (
        <Sfx key={i} at={at + 20 + (dur * 0.6 * i) / VERBS.length} name="pop" volume={0.2} />
      ))}
    </Stage>
  );
};

// ---------------- 4. 使える場所 4つ ----------------

const TermIcon: React.FC = () => (
  <svg width={64} height={64} viewBox="0 0 24 24">
    <rect x="2" y="4" width="20" height="16" rx="3" fill={C.term} />
    <path d="M6 9l3 3-3 3M11 15h6" stroke={C.light} strokeWidth="2" fill="none" strokeLinecap="round" />
  </svg>
);
const EditorIcon: React.FC = () => (
  <svg width={64} height={64} viewBox="0 0 24 24">
    <rect x="2" y="3" width="20" height="18" rx="3" fill="#2b6fd6" />
    <path d="M9 8l-3 4 3 4M15 8l3 4-3 4" stroke="#fff" strokeWidth="2" fill="none" strokeLinecap="round" />
  </svg>
);
const AppWinIcon: React.FC = () => (
  <svg width={64} height={64} viewBox="0 0 24 24">
    <rect x="2" y="4" width="20" height="16" rx="3" fill={C.green} />
    <rect x="2" y="4" width="20" height="4" rx="2" fill="#23885a" />
    <circle cx="5" cy="6" r="0.9" fill="#fff" />
    <circle cx="7.6" cy="6" r="0.9" fill="#fff" />
  </svg>
);
const CloudIcon: React.FC = () => (
  <svg width={64} height={64} viewBox="0 0 24 24">
    <path d="M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.1 9.1 4.5 4.5 0 0 0 7 18z" fill="#6aa9e8" />
  </svg>
);

const SURFACES = [
  { name: "CLI", where: "ターミナル", detail: "codex と打つだけ", Icon: TermIcon },
  { name: "IDE 拡張", where: "エディタ", detail: "VS Code・Cursor など", Icon: EditorIcon },
  { name: "アプリ", where: "デスクトップアプリ", detail: "ChatGPT アプリの Codex", Icon: AppWinIcon },
  { name: "Codex Cloud", where: "クラウド", detail: "chatgpt.com/codex", Icon: CloudIcon },
];

export const SurfacesScene: React.FC<{ scene: S }> = ({ scene }) => {
  const at = scene.lines[1].from;
  const dur = scene.lines[1].duration;
  return (
    <Stage>
      <Title sub="どこで使える？">
        使える場所は <G>4つ</G>
      </Title>
      <div style={{ position: "absolute", left: 20, top: 170, width: 1280, display: "flex", gap: 24 }}>
        {SURFACES.map((s, i) => {
          // 2つ目のセリフで読み上げる順に強調
          const on = useSpring(at + 2 + (dur * 0.8 * i) / SURFACES.length, { damping: 14 });
          const base = useSpring(4 + i * 4);
          return (
            <Card
              key={s.name}
              style={{
                flex: 1,
                padding: "34px 0 30px",
                textAlign: "center",
                opacity: base * (0.45 + on * 0.55),
                transform: `translateY(${(1 - base) * 40 - on * 10}px)`,
                border: `4px solid ${on > 0.5 ? C.green : C.white}`,
              }}
            >
              <div style={{ display: "flex", justifyContent: "center" }}>
                <s.Icon />
              </div>
              <div style={{ ...text(26, C.sub, 700), marginTop: 14 }}>{s.where}</div>
              <div style={{ ...text(46, C.ink), whiteSpace: "nowrap" }}>{s.name}</div>
              <div style={{ ...text(24, C.green, 700), marginTop: 10, whiteSpace: "nowrap" }}>{s.detail}</div>
            </Card>
          );
        })}
      </div>
      {SURFACES.map((_, i) => (
        <Sfx key={i} at={at + 2 + (dur * 0.8 * i) / SURFACES.length} name="pop" volume={0.2} />
      ))}
    </Stage>
  );
};

// ---------------- 5. 実際の画面：公式リポジトリのスクリーンショットを順に拡大 ----------------

// splash.png（1898×1190）の中で、注目する範囲（px）
const STEPS = [
  { x: 160, y: 180, w: 1560, h: 880, label: "" }, // 全体
  { x: 180, y: 190, w: 920, h: 210, label: "① 依頼する" },
  { x: 180, y: 390, w: 920, h: 300, label: "② コードを書き換える" },
  { x: 180, y: 690, w: 1530, h: 200, label: "③ テスト実行・レポート作成" },
  { x: 160, y: 180, w: 1560, h: 880, label: "" },
];
const IMG_W = 1898;
const IMG_H = 1190;

export const CliScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const starts = [0, 30, scene.lines[1].from, scene.lines[2].from, scene.lines[3].from];
  let k = 0;
  starts.forEach((s, i) => {
    if (frame >= s) k = i;
  });
  const prev = STEPS[Math.max(0, k - 1)];
  const cur = STEPS[k];
  const t = k === 0 ? 1 : spring({ frame: frame - starts[k], fps, config: { damping: 200, stiffness: 50 } });
  const lerp = (a: number, b: number) => a + (b - a) * t;
  const view = { x: lerp(prev.x, cur.x), y: lerp(prev.y, cur.y), w: lerp(prev.w, cur.w), h: lerp(prev.h, cur.h) };
  const BOX_W = 1180;
  const BOX_H = 600;
  // 表示範囲が枠に収まるように拡大率を決める
  const scale = Math.min(BOX_W / view.w, BOX_H / view.h);
  const cx = view.x + view.w / 2;
  const cy = view.y + view.h / 2;
  const label = cur.label;
  const lab = useSpring(starts[k] + 4, { damping: 14 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 70, top: 0, width: BOX_W, height: BOX_H, borderRadius: 24, overflow: "hidden", background: "#6b67b0", boxShadow: SHADOW }}>
        <Img
          src={ASSET("media/splash.png")}
          style={{
            position: "absolute",
            width: IMG_W * scale,
            height: IMG_H * scale,
            left: BOX_W / 2 - cx * scale,
            top: BOX_H / 2 - cy * scale,
          }}
        />
        {/* 強調枠 */}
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
      <div style={{ position: "absolute", left: 0, top: 620, width: STAGE.width, display: "flex", justifyContent: "center", gap: 16 }}>
        {label ? (
          <div style={{ transform: `scale(${0.9 + lab * 0.1})`, opacity: lab }}>
            <Pill bg={C.deep} color={C.light} size={32}>
              {label}
            </Pill>
          </div>
        ) : (
          <Pill bg={C.white} color={C.sub} size={24} style={{ boxShadow: SHADOW }}>
            画面：Codex 公式リポジトリ（openai/codex・Apache-2.0）
          </Pill>
        )}
      </div>
      {starts.slice(1, 4).map((s, i) => (
        <Sfx key={i} at={s + 4} name="pop" volume={0.2} />
      ))}
    </Stage>
  );
};

// ---------------- 6. Codex Cloud：タスクを並べて任せる（イメージ） ----------------

const TASKS = [
  { name: "ログイン画面のバグ修正", speed: 1.0 },
  { name: "テストを追加", speed: 0.75 },
  { name: "READMEを更新", speed: 1.35 },
  { name: "依存パッケージの更新", speed: 0.6 },
];

export const CloudScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const parAt = scene.lines[2].from;
  const cloud = useSpring(2, { damping: 14 });
  const note = useSpring(parAt + 30);
  return (
    <Stage>
      <div style={{ position: "absolute", left: 160, top: 0, width: 1000, transform: `scale(${0.9 + cloud * 0.1})`, opacity: cloud }}>
        <div style={{ position: "relative", height: 190, borderRadius: 100, background: `linear-gradient(180deg, #ffffff, ${C.pale})`, boxShadow: SHADOW, display: "flex", alignItems: "center", justifyContent: "center", gap: 22 }}>
          <CloudIcon />
          <div>
            <div style={{ ...text(52, C.ink), lineHeight: 1.1 }}>Codex Cloud</div>
            <div style={text(26, C.green, 700)}>OpenAI が用意したクラウド環境で作業</div>
          </div>
          <ImageTag />
        </div>
      </div>
      <div style={{ position: "absolute", left: 60, top: 240, width: 1200, display: "flex", flexWrap: "wrap", gap: 20 }}>
        {TASKS.map((task, i) => {
          const showAt = i === 0 ? 20 : parAt + 2 + (i - 1) * 8;
          const s = useSpring(showAt, { damping: 14 });
          const p = Math.min(1, Math.max(0, ((frame - showAt) / 150) * task.speed));
          const done = p >= 1;
          return (
            <Card key={task.name} style={{ width: 590, padding: "20px 26px", opacity: s, transform: `translateY(${(1 - s) * 30}px)` }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div style={{ ...text(32, C.ink), whiteSpace: "nowrap" }}>{task.name}</div>
                <Pill bg={done ? C.green : C.pale} color={done ? C.white : C.green} size={22}>
                  {done ? "✓ 完了" : "作業中"}
                </Pill>
              </div>
              <div style={{ marginTop: 14, height: 14, borderRadius: 7, background: C.line, overflow: "hidden" }}>
                <div style={{ width: `${p * 100}%`, height: "100%", background: GRAD }} />
              </div>
            </Card>
          );
        })}
      </div>
      {frame >= parAt ? (
        <div style={{ position: "absolute", left: 0, top: 560, width: STAGE.width, display: "flex", justifyContent: "center", opacity: note }}>
          <Pill bg={C.deep} color={C.light} size={30}>
            同時にいくつも進められる（Plus 以上で利用可）
          </Pill>
        </div>
      ) : null}
      {[20, parAt + 2, parAt + 10, parAt + 18].map((f, i) => (
        <Sfx key={i} at={f} name="pop" volume={0.18} />
      ))}
    </Stage>
  );
};

// ---------------- 7. 安全性：どこまで任せるか ----------------

const LEVELS = [
  { t: "読み取りのみ", s: "ファイルを変更しない", c: "#6aa9e8" },
  { t: "必要なときに確認", s: "大事な操作の前に承認", c: C.green },
  { t: "自動レビューに任せる", s: "別のレビュー役がチェック", c: "#e0a63a" },
];

export const SafetyScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const at = scene.lines[1].from;
  const dur = scene.lines[1].duration;
  // つまみが 1 → 2 → 3 → 2 と動く
  const pos = interpolate(frame, [at + 10, at + dur * 0.35, at + dur * 0.6, at + dur * 0.85], [0, 1, 2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const base = useRise(0, 40);
  return (
    <Stage>
      <Title sub="サンドボックス＋承認">
        <G>どこまで任せるか</G>は自分で決める
      </Title>
      <div style={{ position: "absolute", left: 60, top: 190, width: 1200, ...base }}>
        <Card style={{ padding: "40px 50px 44px" }}>
          <div style={{ position: "relative", height: 16, borderRadius: 8, background: C.line, margin: "10px 120px 40px" }}>
            <div style={{ position: "absolute", left: 0, top: 0, height: 16, width: `${(pos / 2) * 100}%`, borderRadius: 8, background: GRAD }} />
            <div style={{ position: "absolute", top: -14, left: `calc(${(pos / 2) * 100}% - 22px)`, width: 44, height: 44, borderRadius: 22, background: C.white, border: `6px solid ${C.green}`, boxShadow: "0 4px 10px rgba(0,0,0,0.2)" }} />
          </div>
          <div style={{ display: "flex", gap: 24 }}>
            {LEVELS.map((l, i) => {
              const on = Math.max(0, 1 - Math.abs(pos - i));
              return (
                <div key={l.t} style={{ flex: 1, textAlign: "center", padding: "20px 0 22px", borderRadius: 18, background: on > 0.5 ? C.pale : "transparent", border: `3px solid ${on > 0.5 ? l.c : "transparent"}` }}>
                  <div style={{ ...text(36, on > 0.5 ? C.ink : C.gray), whiteSpace: "nowrap" }}>{l.t}</div>
                  <div style={{ ...text(24, C.sub, 700), marginTop: 6 }}>{l.s}</div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>
      <div style={{ position: "absolute", left: 0, top: 560, width: STAGE.width, textAlign: "center", fontFamily: MONO, fontSize: 24, color: C.sub }}>
        例）sandbox_mode = &quot;read-only&quot; ／ approval_policy = &quot;on-request&quot;（公式ヘルプより）
      </div>
      <Sfx at={at + 10} name="pop" volume={0.18} />
    </Stage>
  );
};

// ---------------- 8. AGENTS.md ----------------

const AGENTS_LINES = ["# AGENTS.md", "", "- テストは npm test で実行する", "- コメントは日本語で書く", "- main に直接コミットしない", "- 変更したら README も更新する"];

export const AgentsMdScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const r = useRise(0, 40);
  const shown = Math.floor(Math.max(0, frame - 10) / 14);
  const tip = useSpring(scene.lines[1].from + 4, { damping: 14 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 40, top: 20, ...r }}>
        <Terminal width={720} height={520} title="AGENTS.md">
          <ImageTag dark />
          {AGENTS_LINES.slice(0, shown + 1).map((l, i) => (
            <div key={i} style={{ color: l.startsWith("#") ? C.light : "#e3ebe6", minHeight: 40 }}>
              {l}
            </div>
          ))}
          <span style={{ color: C.light }}>{frame % 20 < 10 ? "▌" : " "}</span>
        </Terminal>
      </div>
      <div style={{ position: "absolute", left: 800, top: 40, width: 480 }}>
        <Card style={{ padding: "28px 30px", ...useRise(20, 30) }}>
          <div style={text(30, C.green)}>プロジェクトのルールを書いておく</div>
          <div style={{ ...text(28, C.ink, 700), marginTop: 12, lineHeight: 1.6 }}>
            Codex が読んで、決まりに沿って作業する
          </div>
        </Card>
        <Card style={{ padding: "26px 30px", marginTop: 24, opacity: tip, transform: `translateY(${(1 - tip) * 30}px)` }}>
          <div style={text(28, C.sub, 700)}>ひな形づくりは</div>
          <div style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 8 }}>
            <Pill bg={C.term} color={C.light} size={34} style={{ fontFamily: MONO }}>
              /init
            </Pill>
            <div style={text(28, C.ink)}>で自動作成</div>
          </div>
        </Card>
      </div>
      <Sfx at={20} name="pop" volume={0.18} />
      <Sfx at={scene.lines[1].from + 4} name="pop" volume={0.2} />
    </Stage>
  );
};

// ---------------- 9. 料金 ----------------

const PLANS = [
  { name: "無料", price: "$0", note: "まず試せる", cloud: false },
  { name: "Go", price: "$8", note: "ちょっとした作業に", cloud: false },
  { name: "Plus", price: "$20", note: "CLI・IDE・Cloud", cloud: true },
  { name: "Pro", price: "$100〜", note: "たっぷり使う人に", cloud: true },
];

export const PriceScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = scene.lines[1].from;
  const l2 = scene.lines[2].from;
  const r = useRise(0, 40);
  const focus = frame < l2 ? "短時間のコーディングタスク" : "週に数回";
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 0, ...r }}>
        <ShotFrame
          src={ASSET("shots/pricing_plans.png")}
          meta={SHOTS.pricing_plans}
          focus={frame >= l1 ? focus : undefined}
          width={740}
          height={600}
          zoomAt={l1}
          highlightAt={frame < l2 ? l1 + 6 : l2 + 6}
          zoomScale={2.4}
          color={C.green}
          label="公式の料金ページ"
          labelColor={C.deep}
        />
      </div>
      <div style={{ position: "absolute", left: 770, top: 0, width: 550 }}>
        <Card style={{ padding: "16px 26px" }}>
          <div style={{ ...text(26, C.sub, 700), padding: "6px 0 10px" }}>Codex は ChatGPT の各プランに含まれる</div>
          {PLANS.map((p, i) => {
            const hi = (frame >= l1 && frame < l2 && i === 0) || (frame >= l2 && i >= 2);
            const s = useSpring(10 + i * 6);
            return (
              <div
                key={p.name}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 14,
                  padding: "16px 14px",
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
          <div style={{ ...text(20, C.sub, 700), padding: "6px 0 4px" }}>※ 月額・2026年11月時点。上限はプランと使い方で変わる</div>
        </Card>
      </div>
      <Sfx at={l1 + 6} name="pop" volume={0.18} />
      <Sfx at={l2 + 6} name="pop" volume={0.18} />
    </Stage>
  );
};

// ---------------- 10. 向き不向き ----------------

const WHO = [
  { title: "向いている人", color: C.green, mark: "◎", items: ["毎日コードを書く", "レビューやテストを任せたい", "作業を並べて進めたい"] },
  { title: "今のままでOK", color: C.gray, mark: "△", items: ["たまに質問するだけ", "コードはほとんど書かない"] },
];

export const WhoScene: React.FC<{ scene: S }> = ({ scene }) => {
  const at = scene.lines[1].from;
  const dur = scene.lines[1].duration;
  return (
    <Stage>
      <div style={{ position: "absolute", left: 40, top: 30, width: 1240, display: "flex", gap: 30, alignItems: "flex-start" }}>
        {WHO.map((col, ci) => {
          const r = useRise(ci * 5, 40);
          return (
            <Card key={col.title} style={{ flex: 1, overflow: "hidden", ...r }}>
              <div style={{ background: col.color, ...text(40, C.white), textAlign: "center", padding: "18px 0 22px" }}>{col.title}</div>
              <div style={{ padding: "8px 34px 20px", minHeight: 360 }}>
                {col.items.map((item, i) => {
                  const p = useSpring(at + 2 + (ci === 0 ? i * 8 : dur * 0.6 + i * 8));
                  return (
                    <div
                      key={item}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 16,
                        padding: "24px 0",
                        borderBottom: i < col.items.length - 1 ? `2px solid ${C.line}` : undefined,
                        opacity: 0.25 + p * 0.75,
                      }}
                    >
                      <span style={text(40, col.color)}>{col.mark}</span>
                      <span style={{ ...text(38, C.ink), whiteSpace: "nowrap" }}>{item}</span>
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

// ---------------- 11. まとめ ----------------

export const SummaryScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const head = useSpring(2, { damping: 12 });
  const subAt = scene.lines[1].from;
  const sub = useSpring(subAt + 2, { damping: 13 });
  return (
    <Stage>
      <div style={{ position: "absolute", left: 0, top: 60, width: STAGE.width, textAlign: "center", opacity: head, transform: `scale(${0.92 + head * 0.08})` }}>
        <div style={text(40, C.sub)}>Codex は「書く」だけじゃない</div>
        <div style={{ ...text(104, C.ink), marginTop: 10, whiteSpace: "nowrap" }}>
          <G>確かめる</G>ところまで
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, top: 330, width: STAGE.width, display: "flex", justifyContent: "center", gap: 18, opacity: head }}>
        {["書く", "直す", "テスト", "レビュー"].map((t, i) => (
          <Pill key={t} bg={i === 2 ? C.green : C.white} color={i === 2 ? C.white : C.ink} size={34} style={{ boxShadow: SHADOW }}>
            {t}
          </Pill>
        ))}
      </div>
      {frame >= subAt ? (
        <div style={{ position: "absolute", left: 0, top: 460, width: STAGE.width, display: "flex", justifyContent: "center", opacity: sub, transform: `translateY(${(1 - sub) * 30}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, background: C.deep, borderRadius: 24, padding: "18px 40px 22px", boxShadow: SHADOW }}>
            <div style={{ width: 50, height: 36, borderRadius: 10, background: "#ff3b3b", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: 0, height: 0, borderTop: "9px solid transparent", borderBottom: "9px solid transparent", borderLeft: `15px solid ${C.white}`, marginLeft: 3 }} />
            </div>
            <div style={text(44, C.white)}>チャンネル登録で次の解説も</div>
          </div>
        </div>
      ) : null}
      <Sfx at={4} name="ding" volume={0.22} />
      <Sfx at={subAt + 2} name="pop" volume={0.22} />
    </Stage>
  );
};

export const SCENES: Record<Scene["type"], React.FC<{ scene: S }>> = {
  hook: HookScene,
  pain: PainScene,
  what: WhatScene,
  surfaces: SurfacesScene,
  cli: CliScene,
  cloud: CloudScene,
  safety: SafetyScene,
  agentsmd: AgentsMdScene,
  price: PriceScene,
  who: WhoScene,
  summary: SummaryScene,
};

