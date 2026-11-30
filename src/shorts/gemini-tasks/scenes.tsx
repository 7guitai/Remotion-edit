import React from "react";
import { Img, interpolate, useCurrentFrame } from "remotion";
import { Pill, useRise, useSpring } from "../common/parts";
import { ShotFrame } from "../common/ShotFrame";
import { TimedScene } from "../common/timeline";
import { ASSET, C, GRAD, Scene, SHADOW, SHOTS, text } from "./theme";

type S = TimedScene<Scene>;
const STAGE_TOP = 360;
const W = 1000;
const lineAt = (scene: S, i: number) => scene.lines[Math.min(i, scene.lines.length - 1)].from;

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "absolute", top: STAGE_TOP, left: 0, width: 1080, height: 700 }}>{children}</div>
);
const Center: React.FC<{ top: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ top, children, style }) => (
  <div style={{ position: "absolute", top, left: 0, width: 1080, display: "flex", justifyContent: "center", ...style }}>{children}</div>
);
const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: C.white, borderRadius: 26, boxShadow: SHADOW, ...style }}>{children}</div>
);
const G: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: C.green }}>{children}</span>;

// Gemini 風のきらめき
export const Sparkle: React.FC<{ size: number; rotate?: number }> = ({ size, rotate = 0 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ transform: `rotate(${rotate}deg)` }}>
    <defs>
      <linearGradient id="spk" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#4f8ef0" />
        <stop offset="0.5" stopColor="#7b8cf0" />
        <stop offset="1" stopColor={C.green} />
      </linearGradient>
    </defs>
    <path d="M12 1C12.8 7.5 16.5 11.2 23 12C16.5 12.8 12.8 16.5 12 23C11.2 16.5 7.5 12.8 1 12C7.5 11.2 11.2 7.5 12 1Z" fill="url(#spk)" />
  </svg>
);

// 公式ブログの画面（Chat / Task の切り替え）
const HeroShot: React.FC<{ width: number; height: number; zoom?: number; hl?: number }> = ({ width, height, zoom = 1, hl = 0 }) => (
  <div style={{ width, height, borderRadius: 24, overflow: "hidden", boxShadow: SHADOW, position: "relative", border: "6px solid #fff" }}>
    <Img src={ASSET("media/hero.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})`, transformOrigin: "53% 72%" }} />
    {hl > 0 ? (
      <div style={{ position: "absolute", left: "38%", top: "62%", width: "24%", height: "17%", border: `6px solid ${C.green}`, borderRadius: 40, opacity: hl, transform: `scale(${1.15 - hl * 0.15})` }} />
    ) : null}
    <div style={{ position: "absolute", left: 14, bottom: 12 }}>
      <Pill bg="rgba(31,58,47,0.85)" color={C.light} size={20}>
        Google 公式ブログの画面
      </Pill>
    </div>
  </div>
);

// ---------------- つかみ ----------------

export const HookScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const at = lineAt(scene, 1);
  const r = useRise(0, 50);
  const a = useSpring(at + 2, { damping: 13 });
  return (
    <Stage>
      <Center top={0} style={r}>
        <HeroShot width={W} height={560} zoom={interpolate(frame, [0, 170], [1, 1.12])} />
      </Center>
      {frame >= at ? (
        <Center top={400} style={{ opacity: a, transform: `translateY(${(1 - a) * 40}px) scale(${0.92 + a * 0.08})` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 22, background: C.deep, borderRadius: 30, padding: "22px 44px 28px", boxShadow: SHADOW, borderBottom: `8px solid ${C.mint}` }}>
            <Sparkle size={88} rotate={frame * 1.5} />
            <div>
              <div style={text(30, C.light, 700)}>Gemini の「タスク」が</div>
              <div style={{ ...text(84, C.white), whiteSpace: "nowrap" }}>
                日本で<span style={{ color: C.light }}>無料</span>に
              </div>
            </div>
          </div>
        </Center>
      ) : null}
    </Stage>
  );
};

// ---------------- ニュース：公式リリースノート ----------------

export const NewsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const r = useRise(0, 50);
  const flags = ["日本", "米国", "韓国", "カナダ", "オーストラリア", "インド"];
  const fl = flags.map((_, i) => useSpring(l1 + 4 + i * 6, { damping: 13 }));
  return (
    <Stage>
      <Center top={0} style={r}>
        <ShotFrame
          src={ASSET("shots/notes.png")}
          meta={SHOTS.notes}
          focus={frame < l1 ? "今なら無料で利用可能" : "米国、インド、カナダ"}
          width={W}
          height={440}
          zoomAt={4}
          highlightAt={frame < l1 ? 12 : l1 + 4}
          zoomScale={1.2}
          color={C.green}
          label="公式リリースノート"
          labelColor={C.deep}
        />
      </Center>
      <Center top={470} style={{ flexWrap: "wrap", gap: 12, width: 1080 }}>
        {flags.map((f, i) => (
          <div key={f} style={{ opacity: fl[i], transform: `scale(${0.8 + fl[i] * 0.2})` }}>
            <Pill bg={i === 0 ? C.green : C.white} color={i === 0 ? C.white : C.ink} size={i === 0 ? 46 : 34} style={{ boxShadow: SHADOW }}>
              {f}
            </Pill>
          </div>
        ))}
      </Center>
    </Stage>
  );
};

// ---------------- チャットとの違い ----------------

export const DiffScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const l2 = lineAt(scene, 2);
  const left = useSpring(l1 + 2, { damping: 14 });
  const right = useSpring(l1 + 30, { damping: 14 });
  const notif = useSpring(l2 + 30, { damping: 11 });
  const prog = interpolate(frame, [l2, l2 + 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Stage>
      <Center top={0} style={{ gap: 24, alignItems: "flex-start" }}>
        <Card style={{ width: 470, overflow: "hidden", opacity: 0.3 + left * 0.7 }}>
          <div style={{ background: C.gray, ...text(40, C.white), textAlign: "center", padding: "14px 0 18px" }}>チャット</div>
          <div style={{ padding: "26px 26px 30px", textAlign: "center" }}>
            <div style={text(30, C.sub, 700)}>質問 → すぐ答える</div>
            <div style={{ ...text(56, C.ink), marginTop: 10 }}>数秒</div>
            <div style={{ ...text(26, C.sub, 700), marginTop: 10 }}>その場のやりとり</div>
          </div>
        </Card>
        <Card style={{ width: 470, overflow: "hidden", opacity: frame >= l1 + 30 ? 0.3 + right * 0.7 : 0.3, border: `5px solid ${frame >= l1 + 30 ? C.green : C.white}` }}>
          <div style={{ background: C.green, ...text(40, C.white), textAlign: "center", padding: "14px 0 18px" }}>タスク</div>
          <div style={{ padding: "26px 26px 30px", textAlign: "center" }}>
            <div style={text(30, C.sub, 700)}>仕事を丸ごと任せる</div>
            <div style={{ ...text(56, C.ink), marginTop: 10 }}>裏で作業</div>
            <div style={{ marginTop: 16, height: 18, borderRadius: 9, background: C.line, overflow: "hidden" }}>
              <div style={{ width: `${prog * 100}%`, height: "100%", background: GRAD }} />
            </div>
          </div>
        </Card>
      </Center>
      {frame >= l2 + 30 ? (
        <Center top={420} style={{ opacity: notif, transform: `translateY(${(1 - notif) * -30}px)` }}>
          <Card style={{ width: 760, display: "flex", alignItems: "center", gap: 20, padding: "20px 28px", border: `3px solid ${C.pale}` }}>
            <Sparkle size={60} />
            <div>
              <div style={text(24, C.sub, 700)}>Gemini ・ 通知（イメージ）</div>
              <div style={text(34, C.ink)}>タスクが完了しました</div>
            </div>
          </Card>
        </Center>
      ) : null}
    </Stage>
  );
};

// ---------------- 使い方 ----------------

export const HowScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const r = useRise(0, 40);
  const hl = useSpring(30, { damping: 14 });
  const z = interpolate(frame, [20, 80], [1, 1.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Stage>
      <Center top={0} style={r}>
        <HeroShot width={W} height={560} zoom={z} hl={frame >= 30 ? hl : 0} />
      </Center>
      <Center top={590}>
        <Pill bg={C.deep} color={C.white} size={38} style={{ boxShadow: SHADOW, padding: "12px 32px 16px" }}>
          入力欄の下で <span style={{ color: C.light }}>「チャット」→「タスク」</span>
        </Pill>
      </Center>
    </Stage>
  );
};

// ---------------- できること ----------------

export const ExamplesScene: React.FC<{ scene: S }> = ({ scene }) => {
  const ex = [
    { t: "旅行の計画", s: "日程をまとめて提案", at: 0 },
    { t: "毎朝のブリーフィング", s: "メールと予定から優先事項を整理", at: 1 },
  ];
  const sp = ex.map((e) => useSpring(lineAt(scene, e.at) + 4, { damping: 14 }));
  return (
    <Stage>
      <Center top={0}>
        <div style={{ ...text(60, C.ink), whiteSpace: "nowrap" }}>
          タスクで<G>できること</G>
        </div>
      </Center>
      <div style={{ position: "absolute", top: 110, left: 40, width: W }}>
        {ex.map((e, i) => (
          <Card key={e.t} style={{ display: "flex", alignItems: "center", gap: 24, padding: "40px 30px", marginBottom: 28, opacity: 0.25 + sp[i] * 0.75, transform: `translateX(${(1 - sp[i]) * 40}px)` }}>
            <div style={{ width: 80, height: 80, borderRadius: 22, background: i === 1 ? C.violet : C.green, display: "flex", alignItems: "center", justifyContent: "center", ...text(40, C.white), flexShrink: 0 }}>
              {i + 1}
            </div>
            <div>
              <div style={{ ...text(46, C.ink), whiteSpace: "nowrap" }}>{e.t}</div>
              <div style={{ ...text(28, C.sub, 700), whiteSpace: "nowrap" }}>{e.s}</div>
            </div>
            {i === 1 ? (
              <div style={{ marginLeft: "auto" }}>
                <Pill bg={C.pale} color={C.green} size={26}>
                  毎日くり返し
                </Pill>
              </div>
            ) : null}
          </Card>
        ))}
      </div>
    </Stage>
  );
};

// ---------------- 注意点 ----------------

export const LimitsScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const l1 = lineAt(scene, 1);
  const l2 = lineAt(scene, 2);
  const t = useSpring(l1 + 2, { damping: 14 });
  const us = useSpring(l2 + 2, { damping: 14 });
  const row = (k: string, free: string, pro: string) => (
    <div key={k} style={{ display: "flex", alignItems: "center", padding: "16px 0", borderBottom: `2px solid ${C.line}` }}>
      <div style={{ ...text(28, C.sub, 700), width: 220 }}>{k}</div>
      <div style={{ ...text(32, C.ink), width: 320 }}>{free}</div>
      <div style={{ ...text(32, C.green), flex: 1 }}>{pro}</div>
    </div>
  );
  return (
    <Stage>
      <Center top={0} style={{ opacity: 0.3 + t * 0.7 }}>
        <Card style={{ width: W, padding: "16px 34px 18px" }}>
          <div style={{ display: "flex", padding: "8px 0 10px", borderBottom: `3px solid ${C.line}` }}>
            <div style={{ width: 220 }} />
            <div style={{ ...text(30, C.ink), width: 320 }}>無料・Plus</div>
            <div style={{ ...text(30, C.green), flex: 1 }}>Pro・Ultra</div>
          </div>
          {row("時間の指定", "「夕方」など", "「毎朝7時」まで")}
          {row("くり返し", "毎日まで", "1時間ごとも可")}
          {row("定期タスク", "10個まで", "50個まで")}
        </Card>
      </Center>
      {frame >= l2 ? (
        <Center top={430} style={{ opacity: us, transform: `translateY(${(1 - us) * 20}px)` }}>
          <Card style={{ width: W, padding: "20px 30px", border: `4px solid ${C.red}` }}>
            <div style={text(34, C.red)}>米国のみ（英語）</div>
            <div style={{ ...text(30, C.ink, 700), marginTop: 6 }}>お店への電話・買い物の代行・メッセージで依頼</div>
          </Card>
        </Center>
      ) : null}
      <div style={{ position: "absolute", top: 640, right: 40, ...text(20, C.sub, 700) }}>※ 2026年11月時点・Google のヘルプより</div>
    </Stage>
  );
};

// ---------------- まとめ ----------------

export const SummaryScene: React.FC<{ scene: S }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const head = useSpring(2, { damping: 12 });
  const saveAt = lineAt(scene, 1);
  const save = useSpring(saveAt + 2, { damping: 13 });
  return (
    <Stage>
      <Center top={60} style={{ opacity: head, transform: `scale(${0.92 + head * 0.08})` }}>
        <div style={{ textAlign: "center" }}>
          <div style={text(42, C.sub)}>答える AI から</div>
          <div style={{ ...text(110, C.ink), whiteSpace: "nowrap" }}>
            <G>動く</G> AI へ
          </div>
        </div>
      </Center>
      {frame >= saveAt ? (
        <Center top={380} style={{ opacity: save, transform: `translateY(${(1 - save) * 40}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 20, background: C.deep, borderRadius: 26, padding: "22px 44px 26px", boxShadow: SHADOW }}>
            <svg width={52} height={52} viewBox="0 0 24 24">
              <path d="M6 2h12a1 1 0 0 1 1 1v19l-7-4.5L5 22V3a1 1 0 0 1 1-1z" fill={C.light} />
            </svg>
            <div style={text(50, C.white)}>保存して今日ためそう</div>
          </div>
        </Center>
      ) : null}
    </Stage>
  );
};

export const SCENES: Record<Scene["type"], React.FC<{ scene: S }>> = {
  hook: HookScene,
  news: NewsScene,
  diff: DiffScene,
  how: HowScene,
  examples: ExamplesScene,
  limits: LimitsScene,
  summary: SummaryScene,
};
