import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { VideoBrief } from "./types";
import { COLORS, FONTS } from "./theme";
import { ensureFontsLoaded } from "./fonts";
import { PaperCanvas } from "./components/PaperCanvas";
import { TechIcon } from "./components/TechIcons";

export const PaperTechThumb: React.FC<{ brief: VideoBrief }> = ({ brief }) => {
  const [handle] = useState(() => delayRender("Loading thumb fonts"));
  useEffect(() => {
    ensureFontsLoaded()
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);

  const t = brief.thumbnail;

  return (
    <AbsoluteFill>
      <PaperCanvas />

      <div
        style={{
          position: "absolute",
          inset: 52,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
        }}
      >
        {/* Top Row: Badge + ZenKakuGothicNew-Black 148-156px Title */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <div
              style={{
                backgroundColor: COLORS.ink,
                color: COLORS.paperBg,
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 34,
                padding: "10px 28px",
                borderRadius: 8,
                letterSpacing: "0.06em",
              }}
            >
              {t.badge}
            </div>
            <div
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 38,
                color: COLORS.muted,
                letterSpacing: "0.02em",
              }}
            >
              {t.subTitle}
            </div>
          </div>

          <div
            style={{
              fontFamily: FONTS.black,
              fontWeight: 900,
              fontSize: 152,
              lineHeight: 1.06,
              color: COLORS.ink,
              letterSpacing: "-0.02em",
              wordBreak: "keep-all",
              overflowWrap: "anywhere",
            }}
          >
            {t.topTitle}
          </div>
        </div>

        {/* Bottom Split: Left Borderless Hardware Silhouettes + Arrows | Right Warm Peach Hero KPI Panel */}
        <div
          style={{
            display: "flex",
            alignItems: "stretch",
            gap: 44,
            height: 540,
            marginTop: 18,
          }}
        >
          {/* Left: Borderless Hardware Silhouettes + Large Directional Arrows */}
          <div
            style={{
              flex: 1.02,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-around",
              padding: "12px 10px",
            }}
          >
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
              <TechIcon type={t.leftIcons[0]} size={210} stroke={COLORS.ink} fill={COLORS.paperBg} />
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 36,
                  color: COLORS.ink,
                }}
              >
                {t.leftLabels[0]}
              </div>
            </div>

            {/* Large directional arrow */}
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontWeight: 500,
                  fontSize: 28,
                  color: COLORS.peachStroke,
                  backgroundColor: COLORS.peachBg,
                  border: `2px solid ${COLORS.peachStroke}`,
                  borderRadius: 8,
                  padding: "6px 18px",
                }}
              >
                {t.arrowLabel}
              </div>
              <svg width={180} height={84} viewBox="0 0 180 84" fill="none">
                <line x1={12} y1={42} x2={142} y2={42} stroke={COLORS.peachStroke} strokeWidth={12} strokeLinecap="round" />
                <polygon points="170,42 126,14 126,70" fill={COLORS.peachStroke} />
              </svg>
            </div>

            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
              <TechIcon type={t.leftIcons[1]} size={210} stroke={COLORS.skyStroke} fill={COLORS.skyBg} />
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontWeight: 700,
                  fontSize: 36,
                  color: COLORS.skyText,
                }}
              >
                {t.leftLabels[1]}
              </div>
            </div>
          </div>

          {/* Right: Warm Peach Hero KPI Contrast Panel */}
          <div
            style={{
              flex: 0.98,
              backgroundColor: COLORS.peachBg,
              border: `4px solid ${COLORS.peachStroke}`,
              borderRadius: 20,
              padding: "36px 42px",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              boxShadow: "0 10px 0 rgba(184, 102, 40, 0.16)",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 36,
                color: COLORS.peachText,
                letterSpacing: "0.03em",
              }}
            >
              {t.kpiLabel}
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div
                style={{
                  fontFamily: FONTS.black,
                  fontWeight: 900,
                  fontSize: 82,
                  color: COLORS.muted,
                  textDecoration: "line-through",
                  textDecorationThickness: "6px",
                  lineHeight: 1.05,
                }}
              >
                {t.kpiBefore}
              </div>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 20,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.black,
                    fontWeight: 900,
                    fontSize: 96,
                    color: COLORS.peachStroke,
                    lineHeight: 1,
                  }}
                >
                  →
                </span>
                <span
                  style={{
                    fontFamily: FONTS.black,
                    fontWeight: 900,
                    fontSize: 134,
                    color: COLORS.ink,
                    lineHeight: 1,
                    letterSpacing: "-0.02em",
                  }}
                >
                  {t.kpiAfter}
                </span>
              </div>
            </div>

            <div
              style={{
                backgroundColor: COLORS.white,
                border: `2px solid ${COLORS.peachStroke}`,
                borderRadius: 10,
                padding: "12px 22px",
                fontFamily: FONTS.sans,
                fontWeight: 700,
                fontSize: 30,
                color: COLORS.peachText,
                textAlign: "center",
              }}
            >
              {t.kpiFootnote}
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
