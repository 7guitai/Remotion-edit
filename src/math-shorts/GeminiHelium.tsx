import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { C, clamp01, lerp, ramp, serif, W } from "./kit";
import { MathShortProps } from "./timeline";

// AIニュースを数字で読む：Gemini Helium（2026/12/18 Google 発表）
// ゴールド = Helium、灰色 = 前のモデル Hydrogen、シアン = 補足

const BGM_VOLUME = 0.06;
const ZUNDA = "#8BD35A";
const GRAY = "#8A8F96";
const sans = "'Noto Sans JP', 'Hiragino Sans', sans-serif";

const pop = (t: number, start: number, dur = 0.45) => {
  const x = clamp01((t - start) / dur);
  if (x <= 0) return 0;
  // 少し行き過ぎて戻る
  return 1 + 0.18 * Math.sin(Math.PI * x) * (1 - x) * 2 - 0 * x;
};

const T: React.FC<{
  x?: number;
  y: number;
  size?: number;
  color?: string;
  opacity?: number;
  scale?: number;
  weight?: number;
  font?: string;
  children: React.ReactNode;
}> = ({ x = W / 2, y, size = 56, color = C.white, opacity = 1, scale = 1, weight = 700, font = serif, children }) =>
  opacity <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: x - 520,
        width: 1040,
        top: y - size * 0.75,
        textAlign: "center",
        fontFamily: font,
        fontWeight: weight,
        fontSize: size,
        lineHeight: 1.5,
        color,
        opacity,
        whiteSpace: "nowrap",
        transform: `scale(${scale})`,
      }}
    >
      {children}
    </div>
  );

// 公式ページの画面（ブラウザ枠つき）
const Browser: React.FC<{ src: string; y: number; w: number; h: number; zoom?: number; opacity: number; children?: React.ReactNode }> = ({
  src,
  y,
  w,
  h,
  zoom = 1,
  opacity,
  children,
}) =>
  opacity <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: (W - w) / 2,
        top: y,
        width: w,
        opacity,
        borderRadius: 22,
        overflow: "hidden",
        background: "#fff",
        boxShadow: "0 0 0 3px rgba(255,255,255,0.25), 0 20px 60px rgba(0,0,0,0.6)",
      }}
    >
      <div style={{ height: 46, background: "#E9EBEE", display: "flex", alignItems: "center", gap: 12, paddingLeft: 20 }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((c) => (
          <div key={c} style={{ width: 16, height: 16, borderRadius: 8, background: c }} />
        ))}
        <div
          style={{
            marginLeft: 18,
            fontFamily: sans,
            fontSize: 22,
            color: "#555",
            background: "#fff",
            borderRadius: 12,
            padding: "4px 18px",
          }}
        >
          aistudio.google.com/docs/whats-new-gemini-helium
        </div>
      </div>
      <div style={{ position: "relative", width: w, height: h, overflow: "hidden" }}>
        <Img src={staticFile(src)} style={{ width: w, transform: `scale(${zoom})`, transformOrigin: "20% 40%" }} />
        {children}
      </div>
    </div>
  );

// 元素記号のタイル
const Tile: React.FC<{ x: number; y: number; num: number; sym: string; name: string; color: string; k: number; s?: number }> = ({
  x,
  y,
  num,
  sym,
  name,
  color,
  k,
  s = 1,
}) =>
  k <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: x - 160,
        top: y - 190,
        width: 320,
        height: 380,
        border: `8px solid ${color}`,
        borderRadius: 24,
        opacity: clamp01(k),
        transform: `scale(${s})`,
        background: "rgba(255,255,255,0.04)",
        color,
        fontFamily: serif,
        fontWeight: 700,
      }}
    >
      <div style={{ position: "absolute", left: 28, top: 14, fontSize: 64 }}>{num}</div>
      <div style={{ position: "absolute", width: "100%", top: 80, textAlign: "center", fontSize: 170, lineHeight: 1.2, fontFamily: sans }}>
        {sym}
      </div>
      <div style={{ position: "absolute", width: "100%", bottom: 22, textAlign: "center", fontSize: 44, fontFamily: sans }}>{name}</div>
    </div>
  );

// 横棒（値に比例）
const Bar: React.FC<{ y: number; label: string; value: number; max: number; color: string; k: number; text: string; x0?: number; len?: number }> = ({
  y,
  label,
  value,
  max,
  color,
  k,
  text,
  x0 = 110,
  len = 860,
}) => {
  if (k <= 0) return null;
  const wpx = (len * value) / max * clamp01(k);
  return (
    <>
      <div style={{ position: "absolute", left: x0, top: y - 70, fontFamily: sans, fontWeight: 700, fontSize: 44, color }}>{label}</div>
      <div style={{ position: "absolute", left: x0, top: y, width: wpx, height: 90, background: color, borderRadius: 14 }} />
      <div
        style={{
          position: "absolute",
          left: x0 + wpx + 20 > x0 + len - 220 ? x0 + wpx - 240 : x0 + wpx + 20,
          width: 220,
          textAlign: x0 + wpx + 20 > x0 + len - 220 ? "right" : "left",
          top: y + 8,
          fontFamily: serif,
          fontWeight: 700,
          fontSize: 60,
          color: x0 + wpx + 20 > x0 + len - 220 ? C.bg : color,
          opacity: clamp01((k - 0.6) / 0.4),
        }}
      >
        {text}
      </div>
    </>
  );
};

const Chip: React.FC<{ x: number; y: number; w: number; text: string; color: string; k: number; filled?: boolean; size?: number }> = ({
  x,
  y,
  w,
  text,
  color,
  k,
  filled,
  size = 44,
}) =>
  k <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        height: size * 2,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        borderRadius: 18,
        border: `5px solid ${color}`,
        background: filled ? color : "rgba(255,255,255,0.04)",
        color: filled ? C.bg : color,
        fontFamily: sans,
        fontWeight: 800,
        fontSize: size,
        opacity: clamp01(k),
        transform: `translateY(${lerp(30, 0, clamp01(k))}px)`,
      }}
    >
      {text}
    </div>
  );

export const GeminiHelium: React.FC<MathShortProps> = ({ narration, starts, durs, voices, bgm }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const end = durationInFrames / fps;
  const at = (i: number, k = 0) => (starts[i] ?? 0) + (durs[i] ?? 0) * k;

  // 同じ scene が続く区間をまとめる
  const sceneOf = (i: number) => (narration[i] as { scene?: string }).scene ?? "";
  const range = (name: string): [number, number, number] => {
    const first = narration.findIndex((_, i) => sceneOf(i) === name);
    let last = first;
    while (last + 1 < narration.length && sceneOf(last + 1) === name) last++;
    const s = first === 0 ? 0 : at(first) - 0.15;
    const e = last + 1 < narration.length ? at(last + 1) - 0.15 : end + 1;
    return [s, e, first];
  };
  const vis = (name: string) => {
    const [s, e] = range(name);
    return (name === "official" ? 1 : ramp(t, s, 0.3)) * (1 - ramp(t, e - 0.3, 0.3));
  };
  const local = (name: string) => t - range(name)[0];

  const cur = narration.findIndex((_, i) => t >= at(i) - 0.1 && t < (narration[i + 1] ? at(i + 1) - 0.1 : end + 1));

  // ---- 各シーン ----
  const MID = 380; // 中央ゾーンの上端

  const official = vis("official");
  const elements = vis("elements");
  const tokens = vis("tokens");
  const price = vis("price");
  const formula = vis("formula");
  const cost = vis("cost");
  const bench = vis("bench");
  const think = vis("think");
  const where = vis("where");
  const quiz = vis("quiz");

  const [, , iElem] = range("elements");
  const [, , iTok] = range("tokens");
  const [, , iPrice] = range("price");
  const [, , iForm] = range("formula");
  const [, , iCost] = range("cost");
  const [, , iBench] = range("bench");
  const [, , iThink] = range("think");
  const [, , iWhere] = range("where");
  const [, , iQuiz] = range("quiz");

  const titlePulse = 1 + 0.05 * Math.sin(t * 5) * (1 - ramp(t, 2, 0.8));

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {/* うっすら方眼 */}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(rgba(255,255,255,0.045) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.045) 2px, transparent 2px)",
          backgroundSize: "90px 90px",
        }}
      />

      {/* 上部：ずっと出しておく見出し */}
      <T y={150} size={40} color={C.b} font={sans} weight={700}>
        AIニュースを数字で読む
      </T>
      <T y={245} size={104} color={C.a} scale={titlePulse} font={sans} weight={900}>
        Gemini Helium
      </T>
      <T y={330} size={36} color={GRAY} font={sans} weight={500}>
        2026.12.18（米国時間） Google 発表
      </T>

      {/* シーン：公式ページ */}
      <Browser src="math/helium/top.png" y={MID + 90} w={980} h={323} zoom={lerp(1, 1.12, clamp01(t / 5))} opacity={official} />
      <T y={MID + 560} size={34} color={GRAY} opacity={official} font={sans} weight={500}>
        出典：Google AI Studio 公式ドキュメント
      </T>
      <T y={MID + 680} size={72} color={C.white} opacity={official * ramp(t, 1.2, 0.3)} scale={pop(t, 1.2) || 1} font={sans} weight={900}>
        新モデル、登場
      </T>
      <T y={MID + 790} size={44} color={C.b} opacity={official * ramp(t, 2.0, 0.3)} font={sans} weight={700}>
        Hydrogen の後継・1か月で更新
      </T>

      {/* シーン：元素の順 */}
      {elements > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: elements }}>
          <Tile x={290} y={MID + 380} num={1} sym="H" name="Hydrogen" color={GRAY} k={ramp(t, at(iElem, 0.05), 0.3)} />
          <T y={MID + 380} size={110} color={C.white} opacity={ramp(t, at(iElem, 0.5), 0.3)} font={sans}>
            →
          </T>
          <Tile
            x={790}
            y={MID + 380}
            num={2}
            sym="He"
            name="Helium"
            color={C.a}
            k={ramp(t, at(iElem, 0.62), 0.3)}
            s={pop(t, at(iElem, 0.62)) || 1}
          />
          <T x={290} y={MID + 640} size={44} color={GRAY} opacity={ramp(t, at(iElem, 0.1), 0.3)} font={sans} weight={700}>
            1か月前のモデル
          </T>
          <T x={790} y={MID + 640} size={44} color={C.a} opacity={ramp(t, at(iElem, 0.7), 0.3)} font={sans} weight={700}>
            今回の新モデル
          </T>
          <T y={MID + 790} size={60} color={C.white} opacity={ramp(t, at(iElem + 1), 0.3)} font={sans} weight={900}>
            原子番号 1 → 2
          </T>
        </div>
      ) : null}

      {/* シーン：出力トークン 4割以上減 */}
      {tokens > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: tokens }}>
          <T y={MID + 90} size={52} color={C.white} font={sans} weight={800}>
            同じ賢さのスコアを出すのに
          </T>
          <T y={MID + 165} size={40} color={GRAY} font={sans} weight={500}>
            必要な出力トークン（Google 発表）
          </T>
          <Bar y={MID + 330} label="Hydrogen" value={100} max={100} color={GRAY} k={ramp(t, at(iTok, 0.15), 0.6)} text="100" />
          <Bar y={MID + 560} label="Helium" value={60} max={100} color={C.a} k={ramp(t, at(iTok, 0.45), 0.6)} text="60以下" />
          <T
            y={MID + 800}
            size={120}
            color={C.a}
            opacity={ramp(t, at(iTok, 0.7), 0.2)}
            scale={pop(t, at(iTok, 0.7)) || 1}
            font={sans}
            weight={900}
          >
            −40%以上
          </T>
        </div>
      ) : null}

      {/* シーン：料金表（公式） */}
      {price > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: price }}>
          <T y={MID + 90} size={50} color={C.white} font={sans} weight={800}>
            料金（100万トークンあたり）
          </T>
          <div
            style={{
              position: "absolute",
              left: 60,
              top: MID + 170,
              width: 960,
              borderRadius: 20,
              overflow: "hidden",
              background: "#fff",
              transform: `scale(${lerp(0.96, 1, ramp(t, at(iPrice), 0.4))})`,
            }}
          >
            <Img src={staticFile("math/helium/price.png")} style={{ width: 960 }} />
            {/* 出力の行を囲む */}
            <div
              style={{
                position: "absolute",
                left: 6,
                top: 150,
                width: 948,
                height: 110,
                border: `7px solid #E8453C`,
                borderRadius: 14,
                opacity: ramp(t, at(iPrice + 1, 0.55), 0.25),
              }}
            />
          </div>
          <T y={MID + 520} size={30} color={GRAY} font={sans} weight={500}>
            出典：Google AI Studio「What&apos;s new in Gemini Helium」
          </T>
          <div style={{ position: "absolute", left: 0, top: MID + 600, width: W, display: "flex", justifyContent: "center", gap: 40, opacity: ramp(t, at(iPrice + 1, 0.2), 0.3) }}>
            {[
              ["Hydrogen", GRAY],
              ["Helium", C.a],
            ].map(([n, c]) => (
              <div key={n} style={{ textAlign: "center", fontFamily: sans, color: c, border: `5px solid ${c}`, borderRadius: 20, padding: "10px 20px", width: 400 }}>
                <div style={{ fontSize: 40, fontWeight: 700 }}>{n}</div>
                <div style={{ fontSize: 58, fontWeight: 900, fontFamily: serif, whiteSpace: "nowrap" }}>出力 $7.50</div>
              </div>
            ))}
          </div>
          <T y={MID + 930} size={86} color={C.white} opacity={ramp(t, at(iPrice + 1, 0.5), 0.25)} scale={pop(t, at(iPrice + 1, 0.5)) || 1} font={sans} weight={900}>
            単価は同じ
          </T>
        </div>
      ) : null}

      {/* シーン：単価 × 量 */}
      {formula > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: formula }}>
          <T y={MID + 150} size={96} color={C.white} opacity={ramp(t, at(iForm), 0.3)}>
            料金 ＝ 単価 × 量
          </T>
          <div style={{ position: "absolute", left: 80, top: MID + 330, width: 920, fontFamily: serif, fontWeight: 700 }}>
            {[
              { n: "Hydrogen", c: GRAY, q: "1", r: "7.5", k: ramp(t, at(iForm, 0.35), 0.3) },
              { n: "Helium", c: C.a, q: "0.6", r: "4.5", k: ramp(t, at(iForm, 0.6), 0.3) },
            ].map((row, i) => (
              <div key={i} style={{ marginBottom: 50, opacity: row.k, transform: `translateX(${lerp(-40, 0, row.k)}px)` }}>
                <div style={{ fontFamily: sans, fontSize: 44, color: row.c }}>{row.n}</div>
                <div style={{ fontSize: 84, color: row.c, whiteSpace: "nowrap" }}>
                  7.5 × {row.q} ＝ <span style={{ fontSize: 108 }}>{row.r}</span>
                  <span style={{ fontSize: 48 }}> ドル</span>
                </div>
              </div>
            ))}
          </div>
          <T y={MID + 830} size={40} color={GRAY} opacity={ramp(t, at(iForm, 0.6), 0.3)} font={sans} weight={500}>
            同じ仕事・同じ賢さで比べたとき（出力分）
          </T>
        </div>
      ) : null}

      {/* シーン：コーディング費用 2〜3割減 */}
      {cost > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: cost }}>
          <T y={MID + 120} size={50} color={C.white} font={sans} weight={800}>
            コーディング費用（Google社内テスト）
          </T>
          {(() => {
            const k = ramp(t, at(iCost, 0.35), 0.8);
            const h = 520;
            return (
              <>
                <div style={{ position: "absolute", left: 230, top: MID + 230, width: 240, height: h, background: GRAY, borderRadius: 16 }} />
                <div
                  style={{
                    position: "absolute",
                    left: 610,
                    top: MID + 230 + h * lerp(0, 0.25, k),
                    width: 240,
                    height: h * lerp(1, 0.75, k),
                    background: C.a,
                    borderRadius: 16,
                  }}
                />
                <div
                  style={{
                    position: "absolute",
                    left: 610,
                    top: MID + 230 + h * 0.2,
                    width: 240,
                    height: h * 0.1,
                    background: "repeating-linear-gradient(45deg, rgba(226,196,142,0.55) 0 12px, transparent 12px 24px)",
                    opacity: k,
                  }}
                />
                <T x={350} y={MID + 800} size={44} color={GRAY} font={sans}>
                  Hydrogen
                </T>
                <T x={730} y={MID + 800} size={44} color={C.a} font={sans}>
                  Helium
                </T>
                <T x={730} y={MID + 150 + h * 0.25 - 10} size={1} color={C.bg}>
                  {" "}
                </T>
              </>
            );
          })()}
          <T y={MID + 900} size={100} color={C.a} opacity={ramp(t, at(iCost, 0.6), 0.2)} scale={pop(t, at(iCost, 0.6)) || 1} font={sans} weight={900}>
            −20〜30%
          </T>
        </div>
      ) : null}

      {/* シーン：長文読解ベンチ */}
      {bench > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: bench }}>
          <T y={MID + 100} size={52} color={C.white} font={sans} weight={800}>
            長い文章を読むテスト
          </T>
          <T y={MID + 175} size={38} color={GRAY} font={sans} weight={500}>
            GraphWalks（256K〜100万トークン）
          </T>
          <Bar y={MID + 360} label="Hydrogen" value={58.5} max={100} color={GRAY} k={ramp(t, at(iBench + 1, 0.2), 0.6)} text="58.5%" />
          <Bar y={MID + 590} label="Helium" value={86.8} max={100} color={C.a} k={ramp(t, at(iBench + 1, 0.55), 0.7)} text="86.8%" />
          <T y={MID + 820} size={96} color={C.a} opacity={ramp(t, at(iBench + 1, 0.85), 0.2)} scale={pop(t, at(iBench + 1, 0.85)) || 1} font={sans} weight={900}>
            ＋28.3ポイント
          </T>
          <T y={MID + 300} size={70} color={C.white} opacity={(1 - ramp(t, at(iBench + 1), 0.2)) * ramp(t, at(iBench), 0.3)} font={sans} weight={900}>
            賢さは？
          </T>
        </div>
      ) : null}

      {/* シーン：思考レベル5段階 */}
      {think > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: think }}>
          <T y={MID + 100} size={52} color={C.white} font={sans} weight={800}>
            考える深さ（思考レベル）
          </T>
          {["minimal", "low", "medium", "high", "xhigh"].map((lv, i) => {
            const k = ramp(t, at(iThink, 0.15 + i * 0.12), 0.25);
            const isNew = i === 0;
            const isDef = i === 3;
            return (
              <React.Fragment key={lv}>
                <Chip
                  x={60 + i * 30}
                  y={MID + 720 - i * 115}
                  w={500 + i * 60}
                  text={lv}
                  color={isNew ? C.b : isDef ? C.a : C.white}
                  filled={isDef}
                  k={k}
                />
                {isNew || isDef ? (
                  <div
                    style={{
                      position: "absolute",
                      left: 60 + i * 30 + 500 + i * 60 + 24,
                      whiteSpace: "nowrap",
                      top: MID + 740 - i * 115,
                      fontFamily: sans,
                      fontWeight: 800,
                      fontSize: 40,
                      color: isNew ? C.b : C.a,
                      opacity: k,
                    }}
                  >
                    {isNew ? "新登場" : "標準"}
                  </div>
                ) : null}
              </React.Fragment>
            );
          })}
          <T y={MID + 930} size={44} color={GRAY} opacity={ramp(t, at(iThink, 0.8), 0.3)} font={sans} weight={500}>
            深いほど賢い・そのぶん出力（料金）も増える
          </T>
        </div>
      ) : null}

      {/* シーン：どこで使える */}
      {where > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: where }}>
          <T y={MID + 100} size={52} color={C.white} font={sans} weight={800}>
            どこで使える？
          </T>
          {[
            ["Google AI Studio", "無料枠あり", C.a],
            ["Gemini API", "開発者向け", C.white],
            ["Gemini アプリ", "AI Pro・Ultra から順次", C.b],
          ].map(([n, s, c], i) => {
            const k = ramp(t, at(iWhere, 0.1 + i * 0.3), 0.3);
            return (
              <div
                key={n}
                style={{
                  position: "absolute",
                  left: 90,
                  top: MID + 220 + i * 210,
                  width: 900,
                  height: 170,
                  border: `5px solid ${c}`,
                  borderRadius: 24,
                  opacity: k,
                  transform: `translateX(${lerp(60, 0, k)}px)`,
                  fontFamily: sans,
                  color: c,
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "center",
                  paddingLeft: 40,
                }}
              >
                <div style={{ fontSize: 58, fontWeight: 900 }}>{n}</div>
                <div style={{ fontSize: 38, fontWeight: 600, opacity: 0.85 }}>{s}</div>
              </div>
            );
          })}
        </div>
      ) : null}

      {/* シーン：最後の問題 */}
      {quiz > 0 ? (
        <div style={{ position: "absolute", inset: 0, opacity: quiz }}>
          <T y={MID + 110} size={70} color={C.b} font={sans} weight={900}>
            問題
          </T>
          <T y={MID + 260} size={52} color={C.white} opacity={ramp(t, at(iQuiz, 0.1), 0.3)} font={sans} weight={700}>
            出力の量：4割減 → 0.6倍
          </T>
          <T y={MID + 360} size={52} color={C.white} opacity={ramp(t, at(iQuiz, 0.55), 0.3)} font={sans} weight={700}>
            深く考えさせて：× 1.5倍
          </T>
          <T y={MID + 550} size={130} color={C.a} opacity={ramp(t, at(iQuiz, 0.8), 0.3)} scale={1 + 0.05 * Math.sin(t * 6)}>
            0.6 × 1.5 ＝ ？
          </T>
          <T y={MID + 740} size={60} color={C.white} opacity={ramp(t, at(iQuiz + 1, 0.1), 0.3)} font={sans} weight={900}>
            Hydrogen より 高い？ 安い？
          </T>
          <T y={MID + 850} size={40} color={GRAY} opacity={ramp(t, at(iQuiz + 1, 0.6), 0.3)} font={sans} weight={500}>
            単価は同じ・答えは概要欄
          </T>
        </div>
      ) : null}

      {/* 下部：セリフ */}
      {cur >= 0 ? (
        <Bubble who={(narration[cur] as { who?: string }).who ?? "t"} text={narration[cur].text} k={ramp(t, at(cur) - 0.1, 0.2)} />
      ) : null}

      {voices.map((v, i) =>
        v ? (
          <Sequence key={i} from={Math.round(starts[i] * fps)}>
            <Audio src={staticFile(v)} />
          </Sequence>
        ) : null,
      )}
      {bgm ? (
        <Audio
          src={staticFile(`bgm/${bgm}`)}
          volume={(f) =>
            interpolate(f, [0, 20, durationInFrames - 45, durationInFrames], [0, BGM_VOLUME, BGM_VOLUME, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          }
          loop
        />
      ) : null}
    </AbsoluteFill>
  );
};

// 先生（白）とずんだもん（緑）の吹き出し
const Bubble: React.FC<{ who: string; text: string; k: number }> = ({ who, text, k }) => {
  const zunda = who === "s";
  const color = zunda ? ZUNDA : C.white;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        width: W - 120,
        top: 1420,
        opacity: k,
        transform: `translateY(${lerp(14, 0, k)}px)`,
        display: "flex",
        flexDirection: "column",
        alignItems: zunda ? "flex-end" : "flex-start",
        gap: 14,
      }}
    >
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 40, color: C.bg, background: color, borderRadius: 40, padding: "4px 28px" }}>
        {zunda ? "ずんだもん" : "先生"}
      </div>
      <div
        style={{
          fontFamily: serif,
          fontWeight: 700,
          fontSize: 52,
          lineHeight: 1.45,
          color,
          border: `4px solid ${color}`,
          borderRadius: 28,
          padding: "20px 32px",
          background: "rgba(255,255,255,0.06)",
          textAlign: "left",
          wordBreak: "keep-all",
          overflowWrap: "anywhere",
        }}
      >
        {text}
      </div>
    </div>
  );
};
