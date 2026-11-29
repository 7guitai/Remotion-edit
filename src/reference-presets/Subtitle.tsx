import React from "react";
import { fontFamily } from "../theme";
import type { SubtitleStyle } from "./types";

// 縦型ショート向けの字幕。\n と最大文字数で改行し、*強調* を色付けする。
// 位置は画面下の UI（いいね・説明欄）を避けた safe area 内に置く。
export const SAFE_AREA = { top: 0.1, bottom: 0.78 }; // 画面高さに対する比率

export const wrapJapanese = (text: string, maxChars: number): string[] => {
  const lines: string[] = [];
  for (const raw of text.split("\n")) {
    let line = "";
    let count = 0;
    let inEmph = false;
    for (const ch of raw) {
      if (ch === "*") {
        inEmph = !inEmph;
        line += ch;
        continue;
      }
      if (count >= maxChars && !"、。！？!?」』）".includes(ch)) {
        lines.push(inEmph ? line + "*" : line);
        line = inEmph ? "*" : "";
        count = 0;
      }
      line += ch;
      count++;
    }
    lines.push(line);
  }
  return lines;
};

const renderEmphasis = (line: string, color: string) =>
  line.split("*").map((part, i) =>
    i % 2 === 1 ? (
      <span key={i} style={{ color }}>
        {part}
      </span>
    ) : (
      <React.Fragment key={i}>{part}</React.Fragment>
    ),
  );

export const Subtitle: React.FC<{
  text: string;
  style: SubtitleStyle;
  fontSize?: number;
  color?: string;
  emphasisColor?: string;
}> = ({ text, style, fontSize = 76, color = "#ffffff", emphasisColor = "#ffd84a" }) => {
  const lines = wrapJapanese(text, style.max_chars_per_line);
  const top = { upper: SAFE_AREA.top, middle: 0.42, lower: 0.665 }[style.position];
  const size = lines.length >= 3 ? fontSize * 0.82 : fontSize;
  return (
    <div
      style={{
        position: "absolute",
        left: "6%",
        right: "6%",
        top: `${top * 100}%`,
        maxHeight: `${(SAFE_AREA.bottom - top) * 100}%`,
        textAlign: "center",
        fontFamily,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1.3,
        color,
        WebkitTextStroke: style.outline ? `${Math.round(size * 0.16)}px #222` : undefined,
        paintOrder: "stroke fill",
        textShadow: "0 6px 0 rgba(0,0,0,0.25)",
      }}
    >
      {lines.map((l, i) => (
        <div key={i}>{renderEmphasis(l, emphasisColor)}</div>
      ))}
    </div>
  );
};
