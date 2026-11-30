import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily } from "../../theme";
import { LAYOUT } from "./layout";
import type { ShortCut, SyncKey, VisualSpec } from "./types";

export const syncDelayMs = (cut: Pick<ShortCut, "top" | "bottom">, key?: SyncKey): number => {
  if (!key) return 0;
  if (key === "top") return cut.top.delay_ms ?? 0;
  const i = Number(key.split("-")[1]);
  const b = cut.bottom?.[i];
  if (!b) throw new Error(`visual sync: ${key} がありません`);
  return b.delay_ms ?? 0;
};

// 中央枠の中身。許諾済み素材（いらすとや等）を配置し、ポップ登場・ゆらぎ・ゆっくりズームを付ける
export const ImageVisual: React.FC<{ spec: VisualSpec; cut: ShortCut; dir: string; durationInFrames: number }> = ({
  spec, cut, dir, durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const zoom = interpolate(frame, [0, durationInFrames], [1, 1.05]);
  return (
    <AbsoluteFill style={{ background: spec.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
        {spec.bgImage ? (
          <Img src={staticFile(`${dir}/${spec.bgImage}`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        ) : null}
        {spec.items.map((it, i) => {
          const show = Math.round((syncDelayMs(cut, it.show) / 1000) * fps);
          const hide = it.hide ? Math.round((syncDelayMs(cut, it.hide) / 1000) * fps) : Infinity;
          if (frame < show || frame >= hide) return null;
          const f = frame - show;
          const s = it.anim === "none" ? 1 : spring({ frame: f, fps, config: { damping: 11, stiffness: 170, mass: 0.7 } });
          const scale = it.anim === "pop" || it.anim === undefined ? interpolate(s, [0, 1], [0.5, 1]) : 1;
          const dx = it.anim === "slide" ? interpolate(s, [0, 1], [-200, 0]) : 0;
          const bob = it.bob ? Math.sin(((frame + i * 13) / fps) * Math.PI) * 6 : 0;
          const common: React.CSSProperties = {
            position: "absolute",
            left: `${it.x * 100}%`,
            top: `${it.y * 100}%`,
            height: `${it.h * 100}%`,
            transform: `translate(-50%, -50%) translate(${dx}px, ${bob}px) scale(${scale}) ${it.flip ? "scaleX(-1)" : ""}`,
            opacity: Math.min(1, f / 3 + 0.2),
          };
          if (it.src) {
            return <Img key={i} src={staticFile(`${dir}/${it.src}`)} style={{ ...common, width: "auto", filter: "drop-shadow(0 6px 0 rgba(0,0,0,0.12))" }} />;
          }
          return (
            <div key={i} style={{ ...common, height: "auto", fontFamily, fontWeight: 800, color: it.color ?? "#C81E1E",
              fontSize: `${it.h * LAYOUT.photoHeight * height}px`, lineHeight: 1, whiteSpace: "nowrap", WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" }}>
              {it.text}
            </div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
