import React from "react";
import { useVideoConfig } from "remotion";
import { FramedCard } from "./FramedCard";
import { LAYOUT, stackFits } from "./layout";
import type { CardSpec } from "./types";

// 下部エリアに最大 3 段のカードを時間差で積み上げる。safe area からはみ出す構成はエラーにする
export const TsukkomiStack: React.FC<{ items: CardSpec[] }> = ({ items }) => {
  const { width, height } = useVideoConfig();
  if (items.length > 3) throw new Error("TsukkomiStack: 最大 3 段です");
  if (!stackFits(items, height)) throw new Error("TsukkomiStack: 下部 safe area に収まりません。文字数か段数を減らしてください");
  return (
    <div
      style={{
        position: "absolute",
        top: LAYOUT.stackTop * height,
        left: LAYOUT.stackLeft * width,
        right: LAYOUT.stackRight * width,
        display: "flex",
        flexDirection: "column",
        gap: LAYOUT.gapPx,
      }}
    >
      {items.map((it, i) => (
        <FramedCard key={i} text={it.text} role={it.role} delayMs={it.delay_ms ?? 0} enterFrom={it.enter ?? "left"} fontScale={it.fontScale} />
      ))}
    </div>
  );
};
