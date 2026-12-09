import "@fontsource/noto-sans-jp/700.css";
import "@fontsource/noto-sans-jp/900.css";
import React from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { LINES, L, count, reading, altitude, T_ZERO, N_FLOAT, LIFT_G } from "./plan";
import { Balloons, Person, Scale, Ground, Trees, CameraRig, clusterRadius, HAND } from "./Scene";

const FONT = "'Noto Sans JP', sans-serif";
const SHADOW = "0 0 3px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.5), 0 4px 22px rgba(0,0,0,0.4)";
const YELLOW = "#ffd21f";
const GREEN = "#5ee36a";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
const sm = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));

// 風船の数から、全体が画面に収まるカメラの距離（なめらかにするため数で決める）
const frameFor = (n: number) => {
  const R = clusterRadius(Math.max(n, 1));
  const top = HAND.y + 1.1 + R * 2.3;
  const h = top + 0.2;
  const vf = (38 * Math.PI) / 180, hf = 2 * Math.atan(Math.tan(vf / 2) * (1080 / 1920));
  const d = Math.max((h / 2) / Math.tan(vf / 2), (R * 1.1) / Math.tan(hf / 2)) * 1.25 + 0.6;
  return { d, cy: h * 0.5 };
};

const Telop: React.FC<{ t: number }> = ({ t }) => {
  const i = LINES.findIndex((l, k) => t >= l.at - 0.05 && t < Math.min(l.end + 0.5, (LINES[k + 1]?.at ?? 1e9) - 0.08));
  if (i < 0) return null;
  const line = LINES[i];
  const o = Math.min(interpolate(t - line.at, [-0.05, 0.12], [0, 1], clamp), interpolate(Math.min(line.end + 0.5, (LINES[i + 1]?.at ?? 1e9) - 0.08) - t, [0, 0.12], [0, 1], clamp));
  return (
    <div style={{ position: "absolute", top: 230, left: 40, right: 40, textAlign: "center", fontFamily: FONT, fontWeight: 900,
      fontSize: i === 0 ? 80 : 58, lineHeight: 1.35, color: "#fff", whiteSpace: "pre-line", opacity: o, textShadow: SHADOW,
      transform: `translateY(${(1 - o) * 10}px)` }}>
      {line.text}
    </div>
  );
};

// 体重計の表示と風船の数
const Hud: React.FC<{ t: number; n: number }> = ({ t, n }) => {
  const o = interpolate(t, [L.n02.at, L.n02.at + 0.4], [0, 1], clamp);
  const kg = reading(n);
  const zero = t >= T_ZERO;
  const pulse = zero ? 1 + 0.08 * Math.exp(-(t - T_ZERO) * 4) * Math.sin((t - T_ZERO) * 30) : 1;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 250, display: "flex", gap: 24, opacity: o, fontFamily: FONT }}>
      <div style={{ flex: 1, background: "rgba(8,10,14,0.82)", borderRadius: 28, padding: "18px 24px 20px", color: "#fff", border: "2px solid rgba(255,255,255,0.18)" }}>
        <div style={{ fontSize: 30, fontWeight: 700, opacity: 0.9 }}>🎈 風船</div>
        <div style={{ fontSize: 76, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.1 }}>
          {n.toLocaleString("ja-JP")}<span style={{ fontSize: 36, marginLeft: 6 }}>個</span>
        </div>
      </div>
      <div style={{ flex: 1.15, background: "#13221c", borderRadius: 28, padding: "18px 24px 20px", color: zero ? YELLOW : GREEN, border: `3px solid ${zero ? YELLOW : "rgba(94,227,106,0.5)"}`, transform: `scale(${pulse})` }}>
        <div style={{ fontSize: 30, fontWeight: 700, color: "#fff", opacity: 0.9 }}>体重計</div>
        <div style={{ fontSize: 76, fontWeight: 900, fontVariantNumeric: "tabular-nums", lineHeight: 1.1 }}>
          {kg >= 10 ? kg.toFixed(2) : kg.toFixed(3)}<span style={{ fontSize: 36, marginLeft: 6 }}>kg</span>
        </div>
      </div>
    </div>
  );
};

// 1個で 11g = 1円玉 11枚
const Coins: React.FC<{ t: number }> = ({ t }) => {
  const o = Math.min(interpolate(t, [L.n04.at - 0.1, L.n04.at + 0.2], [0, 1], clamp), interpolate(t, [L.n05.at - 0.3, L.n05.at], [1, 0], clamp));
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 820, display: "flex", justifyContent: "center", gap: 10, opacity: o, flexWrap: "wrap", padding: "0 160px" }}>
      {Array.from({ length: 11 }, (_, i) => {
        const s = interpolate(t, [L.n04.at + i * 0.06, L.n04.at + i * 0.06 + 0.15], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
        return (
          <div key={i} style={{ width: 92, height: 92, borderRadius: 46, background: "radial-gradient(circle at 35% 30%, #fafafa, #c9ccd1 70%, #9da2a8)",
            border: "3px solid #b3b7bc", transform: `scale(${s})`, display: "flex", alignItems: "center", justifyContent: "center",
            fontFamily: FONT, fontWeight: 900, fontSize: 42, color: "#8a8f95", boxShadow: "0 4px 10px rgba(0,0,0,0.35)" }}>1</div>
        );
      })}
    </div>
  );
};

const Answer: React.FC<{ t: number }> = ({ t }) => {
  const a = T_ZERO;
  const o = Math.min(interpolate(t, [a, a + 0.25], [0, 1], clamp), interpolate(t, [L.n09.at - 0.2, L.n09.at + 0.1], [1, 0], clamp));
  if (o <= 0) return null;
  const s = interpolate(t, [a, a + 0.35], [1.6, 1], { ...clamp, easing: Easing.out(Easing.back(1.8)) });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 700, textAlign: "center", fontFamily: FONT, fontWeight: 900, color: YELLOW, textShadow: SHADOW, opacity: o, transform: `scale(${s})` }}>
      <div style={{ fontSize: 60, color: "#fff" }}>答え</div>
      <div style={{ fontSize: 150, lineHeight: 1.1 }}>約{(Math.round(N_FLOAT / 100) * 100).toLocaleString("ja-JP")}個</div>
    </div>
  );
};

// 浮く理由（ヘリウムは空気の 1/7）
const Why: React.FC<{ t: number }> = ({ t }) => {
  const o = Math.min(interpolate(t, [L.n09.at, L.n09.at + 0.3], [0, 1], clamp), interpolate(t, [L.n10.at - 0.3, L.n10.at], [1, 0], clamp));
  if (o <= 0) return null;
  const box = (label: string, n: number, col: string) => (
    <div style={{ textAlign: "center" }}>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 26px)", gap: 6, padding: 14, borderRadius: 60, background: col, width: 7 * 26 + 6 * 6 + 28, minHeight: 120, alignContent: "center", justifyContent: "center" }}>
        {Array.from({ length: n }, (_, i) => <div key={i} style={{ width: 26, height: 26, borderRadius: 13, background: "rgba(255,255,255,0.9)" }} />)}
      </div>
      <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 40, color: "#fff", marginTop: 10 }}>{label}<div style={{ fontSize: 30, opacity: 0.85 }}>1リットル {n === 14 ? "1.2" : "0.17"}g</div></div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 90, right: 90, top: 560, display: "flex", justifyContent: "center", gap: 70, opacity: o, background: "rgba(8,10,14,0.78)", borderRadius: 32, padding: "26px 0 18px" }}>
      {box("空気", 14, "rgba(70,110,170,0.85)")}
      {box("ヘリウム", 2, "rgba(255,120,160,0.85)")}
    </div>
  );
};

export const BalloonShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const n = count(t);
  const lift = altitude(t);

  // カメラ: 数に合わせて引き、浮いたら少し遅れて追いかける
  const f = frameFor(n);
  const hook = 1 - sm((t - L.n02.at) / 1.2); // 最初は人に寄る
  const d = lerp(f.d, 4.6, hook);
  const cy = lerp(f.cy, 1.05, hook);
  const follow = lift * 0.97;
  const orbit = 0.35 + t * 0.012;
  const camPos = new THREE.Vector3(Math.sin(orbit) * d, cy + follow + lerp(0.6, 0.3, hook) + Math.max(0, lift - 3) * 0.15, Math.cos(orbit) * d);
  const look = new THREE.Vector3(0, cy + follow, 0);

  // 空の色: 上がるほど濃い青に
  const hi = sm(lift / 40);
  const top = `rgb(${lerp(70, 25, hi)}, ${lerp(150, 90, hi)}, ${lerp(235, 200, hi)})`;
  const bottom = `rgb(${lerp(200, 150, hi)}, ${lerp(228, 200, hi)}, ${lerp(250, 245, hi)})`;

  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${top} 0%, ${bottom} 75%)` }}>
      <ThreeCanvas width={width} height={height} gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }} shadows
        onCreated={({ gl }) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05; gl.shadowMap.type = THREE.PCFSoftShadowMap; }}>
        <CameraRig pos={camPos} look={look} fov={38} />
        <fog attach="fog" args={[bottom, 60, 900]} />
        <hemisphereLight args={["#dfefff", "#5d7a3a", 1.1]} />
        <directionalLight position={[6, 14, 8]} intensity={2.2} castShadow
          shadow-mapSize-width={2048} shadow-mapSize-height={2048}
          shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} shadow-camera-near={1} shadow-camera-far={60} />
        <Ground />
        <Trees />
        <Scale />
        <Person lift={lift} t={t} />
        <Balloons n={n} t={t} lift={lift} />
      </ThreeCanvas>
      <Telop t={t} />
      <Coins t={t} />
      <Answer t={t} />
      <Why t={t} />
      <Hud t={t} n={n} />
      <Audio src={staticFile("audio/mix.wav")} />
    </AbsoluteFill>
  );
};
export { LIFT_G };
