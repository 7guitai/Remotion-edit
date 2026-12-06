import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { fontFamily } from "../theme";
import {
  Bank,
  Card,
  Coin,
  CoinStack,
  Note,
  PALETTE,
  Pop,
  useCount,
  usePop,
  Warning,
} from "./parts";

type SceneProps = { beats: number[]; length: number };

// 字幕と重ならないよう、絵は上 150〜880px に収める
const Stage: React.FC<{ children: React.ReactNode; gap?: number }> = ({
  children,
  gap = 80,
}) => (
  <AbsoluteFill
    style={{
      top: 140,
      bottom: 190,
      display: "flex",
      flexDirection: "row",
      justifyContent: "center",
      alignItems: "center",
      gap,
      fontFamily,
      fontWeight: 800,
      color: PALETTE.text,
    }}
  >
    {children}
  </AbsoluteFill>
);

const Big: React.FC<{ size?: number; color?: string; children: React.ReactNode }> = ({
  size = 120,
  color = PALETTE.navy,
  children,
}) => (
  <div style={{ fontSize: size, color, lineHeight: 1.1, whiteSpace: "nowrap" }}>
    {children}
  </div>
);

// 1. つかみ：2倍になるまで何年？
const Hook: React.FC<SceneProps> = ({ beats }) => {
  const frame = useCurrentFrame();
  const wobble = Math.sin(frame / 6) * 6;
  return (
    <Stage gap={60}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
        <CoinStack count={4} appearAt={beats[0]} width={230} />
        <div style={{ fontSize: 52 }}>今のお金</div>
      </div>
      <Pop at={beats[0] + 22}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
          <Big size={150} color={PALETTE.red}>
            <span style={{ display: "inline-block", transform: `rotate(${wobble}deg)` }}>？</span>年
          </Big>
          <svg width="260" height="60" viewBox="0 0 260 60">
            <path d="M10 30 H220" stroke={PALETTE.navy} strokeWidth="10" strokeLinecap="round" />
            <path d="M205 10 L245 30 L205 50 Z" fill={PALETTE.navy} />
          </svg>
        </div>
      </Pop>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
        <CoinStack count={8} appearAt={beats[0] + 34} width={230} />
        <div style={{ fontSize: 40 }}>
          <span style={{ color: PALETTE.red }}>2倍</span>のお金
        </div>
      </div>
      {beats[1] !== undefined ? (
        <Pop at={beats[1] + 10} style={{ position: "absolute", top: 10, right: 150 }}>
          <Card style={{ padding: "20px 36px", fontSize: 48, transform: "rotate(4deg)" }}>
            割り算<span style={{ color: PALETTE.red }}>1回</span>でわかる！
          </Card>
        </Pop>
      ) : null}
    </Stage>
  );
};

// 2. 72の法則とは
const Formula: React.FC<SceneProps> = ({ beats }) => {
  const frame = useCurrentFrame();
  const title = usePop(beats[0]);
  const lift = interpolate(frame, [beats[1] - 10, beats[1] + 6], [0, -170], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const box = (
    label: string,
    sub: string,
    color: string,
    at: number,
  ) => (
    <Pop at={at}>
      <Card style={{ padding: "26px 40px", textAlign: "center", minWidth: 220 }}>
        <div style={{ fontSize: 84, color }}>{label}</div>
        <div style={{ fontSize: 30, color: PALETTE.sub, fontWeight: 500 }}>{sub}</div>
      </Card>
    </Pop>
  );
  return (
    <>
      <Stage>
        <div
          style={{
            transform: `translateY(${lift}px) scale(${title})`,
            display: "flex",
            alignItems: "center",
            gap: 30,
          }}
        >
          <Coin size={150} label="72" />
          <Big size={150}>の法則</Big>
        </div>
      </Stage>
      <Stage gap={34}>
        <div style={{ display: "flex", alignItems: "center", gap: 34, marginTop: 220 }}>
          {box("72", "決まった数", PALETTE.navy, beats[1] + 4)}
          <Pop at={beats[1] + 12}>
            <Big size={90}>÷</Big>
          </Pop>
          {box("年利", "％の数字", PALETTE.green, beats[1] + 20)}
          <Pop at={beats[1] + 28}>
            <Big size={90}>＝</Big>
          </Pop>
          {box("年数", "2倍になるまで", PALETTE.red, beats[1] + 36)}
        </div>
      </Stage>
      <Note>※複利で運用した場合の目安</Note>
    </>
  );
};

// 3. 具体例：横棒グラフ
const Examples: React.FC<SceneProps> = ({ beats }) => {
  const frame = useCurrentFrame();
  const rows = [
    { rate: 1, years: 72, at: 0, color: "#b9c4d3" },
    { rate: 3, years: 24, at: beats[0] + 30, color: PALETTE.navy },
    { rate: 6, years: 12, at: beats[1] + 4, color: PALETTE.green },
  ];
  const max = 1000;
  return (
    <>
      <Stage>
        <div style={{ display: "flex", flexDirection: "column", gap: 46 }}>
          {rows.map((r) => {
            const t = interpolate(frame, [r.at, r.at + 24], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const eased = 1 - Math.pow(1 - t, 3);
            return (
              <div key={r.rate} style={{ display: "flex", alignItems: "center", gap: 30, opacity: Math.min(1, t * 3) }}>
                <div style={{ width: 260, fontSize: 52, textAlign: "right" }}>
                  年利 <span style={{ color: r.color === "#b9c4d3" ? PALETTE.sub : r.color }}>{r.rate}%</span>
                </div>
                <div
                  style={{
                    width: (max * r.years * eased) / 72,
                    height: 92,
                    background: r.color,
                    borderRadius: 18,
                  }}
                />
                <div style={{ fontSize: 60, color: r.color === "#b9c4d3" ? PALETTE.sub : r.color }}>
                  {Math.round(r.years * eased)}年
                </div>
              </div>
            );
          })}
        </div>
      </Stage>
      {beats[1] !== undefined ? (
        <Pop at={beats[1] + 70} sound="ding" style={{ position: "absolute", right: 120, bottom: 230 }}>
          <Card style={{ padding: "22px 34px", fontSize: 44, border: `6px solid ${PALETTE.gold}` }}>
            年利×2 ➜ 年数<span style={{ color: PALETTE.red }}>½</span>
          </Card>
        </Pop>
      ) : null}
      <Note>※複利で運用した場合の目安</Note>
    </>
  );
};

// 4. 低金利の預金
const BankScene: React.FC<SceneProps> = ({ beats }) => {
  const frame = useCurrentFrame();
  const years = useCount(0, beats[1] + 20, beats[1] + 70, 360);
  const life = interpolate(frame, [beats[1] + 80, beats[1] + 100], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <Stage gap={110}>
      <Pop at={beats[0]}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
          <Bank size={320} />
          <Card style={{ padding: "12px 30px", fontSize: 50, marginTop: -10 }}>
            年利 <span style={{ color: PALETTE.green }}>0.2%</span>
          </Card>
        </div>
      </Pop>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 24, width: 820 }}>
        <div style={{ fontSize: 44, color: PALETTE.sub, opacity: frame > beats[1] ? 1 : 0 }}>
          72 ÷ 0.2 ＝
        </div>
        <Big size={200} color={PALETTE.red}>
          {frame > beats[1] + 20 ? `${Math.round(years)}年` : ""}
        </Big>
        <div style={{ opacity: life, display: "flex", flexDirection: "column", gap: 14, width: 820 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 32 }}>
            <div style={{ width: 160 }}>人の一生</div>
            <div style={{ width: (820 - 140) * (84 / 360) * life, height: 34, background: PALETTE.navy, borderRadius: 8 }} />
            <div>約84年</div>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 32 }}>
            <div style={{ width: 160 }}>2倍まで</div>
            <div style={{ width: (820 - 300) * life, height: 34, background: PALETTE.red, borderRadius: 8 }} />
            <div style={{ whiteSpace: "nowrap" }}>360年</div>
          </div>
        </div>
      </div>
    </Stage>
  );
};

// 5. 借金
const Debt: React.FC<SceneProps> = ({ beats }) => {
  const frame = useCurrentFrame();
  const amount = useCount(100, beats[1] + 30, beats[1] + 80, 200);
  const shake = frame > beats[1] + 80 && frame < beats[1] + 92 ? Math.sin(frame * 2.4) * 8 : 0;
  return (
    <Stage gap={90}>
      <Pop at={beats[0]}>
        <Warning size={260} />
      </Pop>
      {frame >= beats[1] ? (
        <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
          <Pop at={beats[1]}>
            <Card style={{ padding: "26px 36px", textAlign: "center" }}>
              <div style={{ fontSize: 34, color: PALETTE.sub }}>借金（年利15%）</div>
              <div style={{ fontSize: 76 }}>100万円</div>
            </Card>
          </Pop>
          <Pop at={beats[1] + 16}>
            <div style={{ textAlign: "center", fontSize: 40, color: PALETTE.red }}>
              約5年
              <svg width="180" height="50" viewBox="0 0 180 50">
                <path d="M6 25 H140" stroke={PALETTE.red} strokeWidth="10" strokeLinecap="round" />
                <path d="M128 5 L170 25 L128 45 Z" fill={PALETTE.red} />
              </svg>
              <div style={{ fontSize: 26, color: PALETTE.sub }}>72÷15＝4.8</div>
            </div>
          </Pop>
          <Pop at={beats[1] + 30}>
            <Card
              style={{
                padding: "26px 36px",
                textAlign: "center",
                border: `6px solid ${PALETTE.red}`,
                transform: `translateX(${shake}px)`,
              }}
            >
              <div style={{ fontSize: 34, color: PALETTE.sub }}>返す額</div>
              <div style={{ fontSize: 76, color: PALETTE.red }}>{Math.round(amount)}万円</div>
            </Card>
          </Pop>
        </div>
      ) : (
        <Pop at={beats[0] + 12}>
          <Big size={110}>借金にも当てはまる！</Big>
        </Pop>
      )}
    </Stage>
  );
};

// 6. インフレ
const Inflation: React.FC<SceneProps> = ({ beats }) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [beats[0] + 50, beats[0] + 110], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const years = Math.round(36 * t);
  const value = Math.round(1000 / Math.pow(1.02, years) / 10) * 10;
  // 面積が価値に比例するようにコインを縮める
  const scale = Math.sqrt(value / 1000);
  return (
    <Stage gap={140}>
      <Pop at={beats[0]}>
        <Card style={{ padding: "30px 44px", textAlign: "center" }}>
          <div style={{ fontSize: 36, color: PALETTE.sub }}>物価の上昇</div>
          <div style={{ fontSize: 90, color: PALETTE.red }}>毎年 +2%</div>
        </Card>
      </Pop>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", width: 800 }}>
        <div style={{ fontSize: 46 }}>
          <span style={{ color: PALETTE.navy }}>{years}</span>年後
        </div>
        <div style={{ height: 380, display: "flex", alignItems: "center" }}>
          <div style={{ transform: `scale(${scale})` }}>
            <Coin size={340} label="¥" />
          </div>
        </div>
        <div style={{ fontSize: 52 }}>
          1,000円の価値 ➜ <span style={{ color: PALETTE.red }}>{value.toLocaleString()}円</span>分
        </div>
      </div>
    </Stage>
  );
};

// 7. まとめ
const Summary: React.FC<SceneProps> = ({ beats }) => (
  <Stage>
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 56 }}>
      <Pop at={beats[0] + 6}>
        <Card style={{ padding: "30px 60px", fontSize: 76, border: `8px solid ${PALETTE.gold}` }}>
          72 ÷ 年利 ＝ <span style={{ color: PALETTE.red }}>2倍になる年数</span>
        </Card>
      </Pop>
      {beats[1] !== undefined ? (
        <div style={{ display: "flex", gap: 60 }}>
          <Pop at={beats[1] + 4}>
            <Card style={{ padding: "24px 50px", fontSize: 58, background: PALETTE.green, color: "white" }}>
              増やす ➜ 味方
            </Card>
          </Pop>
          <Pop at={beats[1] + 34}>
            <Card style={{ padding: "24px 50px", fontSize: 58, background: PALETTE.red, color: "white" }}>
              借りる ➜ 敵
            </Card>
          </Pop>
        </div>
      ) : null}
    </div>
  </Stage>
);

// 8. エンディング
const Outro: React.FC<SceneProps> = ({ beats }) => (
  <>
    <Stage>
      <Pop at={beats[0]} sound="ding">
        <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
          <Coin size={180} label="72" />
          <Big size={110}>ご視聴ありがとうございました</Big>
        </div>
      </Pop>
    </Stage>
    <div
      style={{
        position: "absolute",
        top: 60,
        right: 60,
        fontFamily,
        fontWeight: 500,
        fontSize: 24,
        color: PALETTE.sub,
        textAlign: "right",
        lineHeight: 1.6,
      }}
    >
      BGM：甘茶の音楽工房「{"シンプルスタイル"}」
      <br />
      音声：Open JTalk ／ 編集：Remotion
    </div>
  </>
);

export const SCENES: Record<string, React.FC<SceneProps>> = {
  hook: Hook,
  formula: Formula,
  examples: Examples,
  bank: BankScene,
  debt: Debt,
  inflation: Inflation,
  summary: Summary,
  outro: Outro,
};

export const SCENE_LABELS: Record<string, string> = {
  hook: "お金が2倍になるまで",
  formula: "72の法則とは",
  examples: "具体例",
  bank: "低金利の預金",
  debt: "借金の場合",
  inflation: "物価が上がると",
  summary: "まとめ",
  outro: "おわりに",
};
