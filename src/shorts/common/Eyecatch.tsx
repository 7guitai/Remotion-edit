import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT } from "./theme";
import { ChapterBreak } from "./timeline";

// 章の切れ目に出すアイキャッチ（全画面）。音は ShortAudio の mutes で消す。
// 次の章の番号と名前を大きく出し、章の進み具合をドットで見せる。
export const Eyecatches: React.FC<{
  breaks: ChapterBreak[];
  chapters: string[];
  width: number;
  height: number;
  colors: { bg: string; ink: string; accent: string; soft: string; sub: string };
  logo?: React.ReactNode;
  label?: string; // 番組名など
}> = ({ breaks, chapters, width, height, colors, logo, label }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const b = breaks.find((x) => frame >= x.from && frame < x.to);
  if (!b) return null;
  const t = frame - b.from;
  const len = b.to - b.from;
  const fade = interpolate(t, [0, 6, len - 6, len], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const s = spring({ frame: t - 3, fps, config: { damping: 16, stiffness: 160 } });
  const wide = width > height;
  const big = wide ? 120 : 110;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width, height, zIndex: 20, opacity: fade, background: colors.bg, overflow: "hidden" }}>
      {/* やわらかい円 */}
      <div
        style={{
          position: "absolute",
          left: width / 2 - height * 0.55,
          top: height * -0.05,
          width: height * 1.1,
          height: height * 1.1,
          borderRadius: "50%",
          background: colors.soft,
          transform: `scale(${0.85 + s * 0.15})`,
        }}
      />
      <div style={{ position: "absolute", left: 0, top: 0, width, height, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
        {logo ? <div style={{ marginBottom: 24, opacity: s }}>{logo}</div> : null}
        {label ? <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 28, color: colors.sub, letterSpacing: "0.1em", opacity: s }}>{label}</div> : null}
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 34, color: colors.accent, letterSpacing: "0.2em", marginTop: 10, opacity: s }}>
          CHAPTER {String(b.index).padStart(2, "0")}
        </div>
        <div
          style={{
            fontFamily: FONT,
            fontWeight: 900,
            fontSize: big,
            color: colors.ink,
            lineHeight: 1.15,
            marginTop: 6,
            whiteSpace: "nowrap",
            transform: `translateY(${(1 - s) * 30}px)`,
            opacity: s,
          }}
        >
          {b.chapter}
        </div>
        <div style={{ display: "flex", gap: 14, marginTop: 34, opacity: s }}>
          {chapters.map((c, i) => (
            <div
              key={c}
              style={{
                width: i + 1 === b.index ? 46 : 16,
                height: 16,
                borderRadius: 8,
                background: i + 1 <= b.index ? colors.accent : "rgba(0,0,0,0.12)",
              }}
            />
          ))}
        </div>
      </div>
    </div>
  );
};
