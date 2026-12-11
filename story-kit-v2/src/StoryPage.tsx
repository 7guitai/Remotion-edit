import React from "react";
import { loadFont } from "@remotion/fonts";
import { AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Layer, StorySlide } from "./episodes";
import { roundFamily as fontFamily } from "./theme";

// 心にしみる話（縦型 1080×1920）：上に作品名の帯、その下いっぱいにいらすとやの場面。字幕は場面の上に大きく（白文字＋ピンクのフチ）。
// 回想（past）はセピア色。メモ（note）と山のようなメモ（pile）はコードで描く（手書き風の文字）
const HAND = "YujiSyukuStory";
loadFont({ family: HAND, url: staticFile("fonts/YujiSyuku-Regular.ttf"), weight: "400" });

const HEAD = 300;

// キャラの動き：出方（最初の 0.4 秒）と、そのあとずっと続く動き。足もと（下の真ん中）を軸に動かす
export const motion = (l: Layer, f: number) => {
  if (f < 0) return "";
  const enter = l.enter ?? "pop";
  const p = Math.min(1, f / 12);
  const e = 1 - (1 - p) ** 3;
  let tx = 0;
  let ty = 0;
  let sx = 1;
  let sy = 1;
  let r = 0;
  if (enter === "pop") {
    // ぽよんと出る（少し大きくなってから戻る）
    const s = p < 0.6 ? (p / 0.6) * 1.08 : 1.08 - ((p - 0.6) / 0.4) * 0.08;
    sx = s;
    sy = s;
  } else if (enter === "slideL") tx = -(1 - e) * 900;
  else if (enter === "slideR") tx = (1 - e) * 900;
  else if (enter === "rise") ty = (1 - e) * 500;
  else if (enter === "drop") {
    ty = -(1 - e) * 400;
    // 着地でつぶれる
    if (p >= 1 && f < 18) {
      const q = (f - 12) / 6;
      sy = 1 - 0.06 * Math.sin(q * Math.PI);
      sx = 1 + 0.04 * Math.sin(q * Math.PI);
    }
  }
  const t = f / 30;
  switch (l.anim ?? "breathe") {
    case "breathe":
      sy *= 1 + 0.012 * Math.sin(t * Math.PI * 1.1);
      sx *= 1 - 0.006 * Math.sin(t * Math.PI * 1.1);
      break;
    case "bob":
      ty += Math.sin(t * Math.PI * 1.6) * 8;
      break;
    case "sway":
      r += Math.sin(t * Math.PI * 0.9) * 2.2;
      break;
    case "shake":
      tx += Math.sin(f * 2.1) * 4;
      r += Math.sin(f * 1.7) * 0.6;
      break;
    case "hop": {
      const h = Math.abs(Math.sin(t * Math.PI * 1.4));
      ty -= h * 22;
      sy *= 1 + (1 - h) * 0.02;
      break;
    }
    case "float":
      ty += Math.sin(t * Math.PI * 0.8) * 14;
      r += Math.sin(t * Math.PI * 0.6) * 1.5;
      break;
    case "bow": {
      // お辞儀：0.25 秒後から 0.35 秒かけて深く頭を下げ（足もと軸で縦につぶし・沈め・前に傾ける）、そのまま止める
      const b = Math.min(1, Math.max(0, (t - 0.25) / 0.35));
      const e2 = 1 - (1 - b) ** 3;
      sy *= 1 - 0.13 * e2;
      ty += 40 * e2;
      r += 4 * e2;
      break;
    }
    case "nod": {
      const k = t % 1.6;
      r += k < 0.5 ? Math.sin((k / 0.5) * Math.PI) * 3 : 0;
      sy *= 1 + 0.01 * Math.sin(t * Math.PI);
      break;
    }
    // ↓ 派手な動き（スカッと系）
    case "jump": {
      // 大きく跳ねる（着地でつぶれる）
      const ph = (t * 1.5) % 1;
      const up = Math.sin(Math.min(1, ph / 0.7) * Math.PI);
      ty -= ph < 0.7 ? up * 70 : 0;
      if (ph >= 0.7) { const q = (ph - 0.7) / 0.3; sy *= 1 - 0.1 * Math.sin(q * Math.PI); sx *= 1 + 0.07 * Math.sin(q * Math.PI); }
      else { sy *= 1 + 0.05 * up; sx *= 1 - 0.03 * up; }
      break;
    }
    case "stretch": {
      // びよーんと伸び縮み
      const k = Math.sin(t * Math.PI * 2.2);
      sy *= 1 + 0.09 * k;
      sx *= 1 - 0.06 * k;
      break;
    }
    case "tremble":
      // ガタガタ震える（怖い・焦り）
      tx += (random(`tr${f}`) - 0.5) * 16;
      ty += (random(`ty${f}`) - 0.5) * 6;
      break;
    case "rage": {
      // 怒り：小刻みに揺れながら膨らむ
      tx += Math.sin(f * 2.4) * 9;
      const k = 1 + 0.05 * Math.abs(Math.sin(t * Math.PI * 3));
      sx *= k; sy *= k;
      break;
    }
    case "lunge": {
      // 迫ってくる（0.3 秒で大きく、前のめり）
      const k = Math.min(1, t / 0.3);
      const e3 = 1 - (1 - k) ** 3;
      sx *= 1 + 0.16 * e3; sy *= 1 + 0.16 * e3;
      ty += 30 * e3;
      tx += Math.sin(f * 2.2) * 3 * e3;
      break;
    }
    case "wobble":
      // 左右に大きく揺れる（ドヤ顔・浮かれ）
      r += Math.sin(t * Math.PI * 1.8) * 6;
      tx += Math.sin(t * Math.PI * 1.8) * 14;
      break;
    case "laugh": {
      // 小馬鹿にして笑う：小刻みに上下
      ty -= Math.abs(Math.sin(t * Math.PI * 5)) * 16;
      r += Math.sin(t * Math.PI * 2.5) * 2.5;
      break;
    }
    case "sink": {
      // しょんぼり沈む
      const k = Math.min(1, t / 0.6);
      const e4 = 1 - (1 - k) ** 2;
      ty += 70 * e4; sy *= 1 - 0.06 * e4;
      r += Math.sin(t * Math.PI * 0.8) * 1;
      break;
    }
    case "slam": {
      // ドンと迫る：最初に大きく出て、震えて止まる
      const k = Math.min(1, t / 0.18);
      const big = 1.35 - 0.25 * k;
      sx *= big; sy *= big;
      if (t > 0.18 && t < 0.5) tx += Math.sin(f * 3) * 10 * (1 - (t - 0.18) / 0.32);
      break;
    }
    default:
      break;
  }
  return `translate(${tx}px, ${ty}px) rotate(${r}deg) scale(${sx}, ${sy})`;
};


const Note: React.FC<{ text: string; x: number; y: number; w: number; rot: number; show: number; size?: number; color?: string }> = ({ text, x, y, w, rot, show, size, color }) => (
  <div
    style={{
      position: "absolute",
      left: x - w / 2,
      top: y,
      width: w,
      padding: `${w * 0.08}px ${w * 0.09}px`,
      background: "linear-gradient(180deg, #fffdf3, #f6efd9)",
      boxShadow: "0 12px 26px rgba(0,0,0,0.3)",
      transform: `rotate(${rot}deg) scale(${0.85 + show * 0.15})`,
      opacity: show,
      fontFamily: HAND,
      fontSize: size ?? Math.min(w * 0.14, 72),
      lineHeight: 1.6,
      color: color ?? "#3b2a1e",
      whiteSpace: "pre-wrap",
      backgroundImage: "repeating-linear-gradient(180deg, transparent 0 58px, rgba(120,150,190,0.25) 58px 60px)",
    }}
  >
    {text}
  </div>
);

export const StoryPage: React.FC<{ slide: StorySlide; title: [string, string] }> = ({ slide, title }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const fade = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const capText = slide.text;
  // 字幕は一番長い行が横幅に収まる大きさ（縦型は最大 92px、横長は最大 84px）
  const capLongest = Math.max(...capText.split("\n").map((l) => l.length));
  const capSize = slide.textSize ?? Math.min(92, Math.floor(980 / Math.max(1, capLongest)));
  const zoom = 1 + 0.06 * (frame / Math.max(1, durationInFrames));
  const show = (at: number) => interpolate(frame, [at, at + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  if (slide.endCard) {
    return (
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #3a2a24, #0d0807 75%)", alignItems: "center", justifyContent: "center" }}>
        <div
          style={{
            fontFamily,
            fontWeight: 900,
            fontSize: 72,
            lineHeight: 1.55,
            color: "#fff6e8",
            textAlign: "center",
            whiteSpace: "pre",
            opacity: show(6),
            textShadow: "0 0 24px rgba(255,200,140,0.45)",
          }}
        >
          {slide.text}
        </div>
      </AbsoluteFill>
    );
  }

  // 人物・物・メモ（縦型の場面の座標：横 1080・縦 1620、y は画面の上からの値なので HEAD を引く）
  const actors = (
    <>
      {(slide.layers ?? []).map((l, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: l.x - l.w / 2,
            top: l.y - HEAD,
            width: l.w,
          }}
        >
          <Img
            src={staticFile(`story/${l.src}`)}
            style={{
              display: "block",
              width: "100%",
              transformOrigin: "50% 100%",
              transform: `${motion(l, frame - fps * (l.at ?? 0))} ${l.flip ? "scaleX(-1)" : ""} rotate(${l.rot ?? 0}deg)`,
              opacity: (l.enter ?? "pop") === "fade" ? show(fps * (l.at ?? 0)) : frame >= fps * (l.at ?? 0) ? 1 : 0,
            }}
          />
        </div>
      ))}
      {slide.pile
        ? Array.from({ length: 34 }).map((_, i) => (
            <Note
              key={i}
              text={i === 33 ? "今日も\nがんばれ" : ""}
              x={540 + (random(`px${i}`) - 0.5) * 640}
              y={760 + (random(`py${i}`) - 0.5) * 380 - i * 6}
              w={300}
              rot={(random(`pr${i}`) - 0.5) * 50}
              show={show(2 + i * 1.2)}
              size={44}
            />
          ))
        : null}
      {slide.note ? (
        <Note text={slide.note.text} x={slide.note.x} y={slide.note.y - HEAD} w={slide.note.w} rot={slide.note.rot ?? -4} show={show(slide.note.at ?? 6)} color={slide.note.color} />
      ) : null}
    </>
  );

  const top = HEAD;
  return (
    <AbsoluteFill style={{ background: "#120b08" }}>
      {/* 場面：背景＋人物。回想はセピア */}
      <AbsoluteFill
        style={{
          top,
          overflow: "hidden",
          opacity: fade,
          filter: slide.past ? "sepia(0.75) saturate(0.85) brightness(0.96) contrast(0.95)" : undefined,
        }}
      >
        <div style={{ position: "absolute", inset: 0, transform: `scale(${zoom})`, transformOrigin: "50% 60%" }}>
          {slide.bg ? (
            <Img src={staticFile(`story/${slide.bg}`)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: slide.bgBlur ? "blur(3px)" : undefined }} />
          ) : (
            <div style={{ position: "absolute", inset: 0, background: slide.bgColor ?? "#fbf3e4" }} />
          )}
          {actors}
        </div>
        {/* 回想は四隅を少し暗く */}
        {slide.past ? <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(40,20,5,0.45) 100%)" }} /> : null}
      </AbsoluteFill>
      {/* 字幕 */}
      <div
        style={{
          position: "absolute",
          left: 30,
          right: 30,
          top: HEAD + 36,
          textAlign: "center",
          fontFamily,
          fontWeight: 900,
          fontSize: capSize,
          lineHeight: 1.22,
          whiteSpace: "pre",
          color: "#ffffff",
          WebkitTextStroke: `${Math.round(capSize * 0.22)}px #e8457a`,
          paintOrder: "stroke fill",
          textShadow: "0 6px 14px rgba(0,0,0,0.35)",
          opacity: show(2),
        }}
      >
        {capText}
      </div>
      {/* 上の帯：作品名 */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 0,
            height: HEAD,
            background: "linear-gradient(180deg, #000 0%, #1b100b 100%)",
            borderBottom: "6px solid #c9a24a",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "flex-end",
            paddingBottom: 26,
          }}
        >
          <div style={{ fontFamily, fontWeight: 900, fontSize: 56, color: "#e9c46a", letterSpacing: "0.12em", WebkitTextStroke: "8px #2a1608", paintOrder: "stroke fill" }}>
            {title[0]}
          </div>
          <div style={{ fontFamily, fontWeight: 900, fontSize: 84, color: "#fff", WebkitTextStroke: "14px #b0172f", paintOrder: "stroke fill", lineHeight: 1.1 }}>
            {title[1]}
          </div>
        </div>
    </AbsoluteFill>
  );
};
