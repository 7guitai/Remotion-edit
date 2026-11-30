import React from "react";
import { useVideoConfig } from "remotion";
import { fontFamily } from "../../theme";
import { LAYOUT } from "./layout";

// 中央の画像枠。子要素（許諾済み画像や自作イラスト）を枠に収め、任意で下端中央にラベル帯を重ねる
export const CenterPhotoFrame: React.FC<{ caption?: string; children: React.ReactNode }> = ({ caption, children }) => {
  const { width, height } = useVideoConfig();
  const w = LAYOUT.photoWidth * width;
  return (
    <div
      style={{
        position: "absolute",
        top: LAYOUT.photoTop * height,
        left: (width - w) / 2,
        width: w,
        height: LAYOUT.photoHeight * height,
      }}
    >
      <div style={{ position: "absolute", inset: 0, overflow: "hidden", border: "6px solid #000", background: "#fff" }}>{children}</div>
      {caption ? <PhotoCaptionPill text={caption} /> : null}
    </div>
  );
};

export const PhotoCaptionPill: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 0, right: 0, bottom: -34, display: "flex", justifyContent: "center" }}>
    <div
      style={{
        background: "#fff",
        border: "5px solid #000",
        color: "#C81E1E",
        fontFamily,
        fontWeight: 800,
        fontSize: 50,
        padding: "6px 30px",
        borderRadius: 4,
      }}
    >
      {text}
    </div>
  </div>
);
