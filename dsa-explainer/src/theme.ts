import { AccentTone } from "./types";

export const COLORS = {
  paperBg: "#FAF8F2",
  gridLine: "#ECE7DC",
  frameStroke: "#3B352E",
  cornerFill: "#E8B98A",
  ink: "#2A2724",
  muted: "#6E685F",
  white: "#FFFFFF",
  peachBg: "#F7E3CC",
  peachStroke: "#B86628",
  peachText: "#8C4816",
  skyBg: "#DDEBF5",
  skyStroke: "#2F6E96",
  skyText: "#1F4F6E",
  mintBg: "#DFF0E3",
  mintStroke: "#2F6E4E",
  mintText: "#1E4F37",
  neutralBg: "#F1EDE4",
  neutralStroke: "#6E685F",
  neutralText: "#3B352E",
};

const TONES_RAW: Record<
  AccentTone,
  { bg: string; stroke: string; text: string }
> = {
  peach: {
    bg: COLORS.peachBg,
    stroke: COLORS.peachStroke,
    text: COLORS.peachText,
  },
  sky: {
    bg: COLORS.skyBg,
    stroke: COLORS.skyStroke,
    text: COLORS.skyText,
  },
  mint: {
    bg: COLORS.mintBg,
    stroke: COLORS.mintStroke,
    text: COLORS.mintText,
  },
  neutral: {
    bg: COLORS.neutralBg,
    stroke: COLORS.neutralStroke,
    text: COLORS.neutralText,
  },
};

export const FONTS = {
  sans: '"BIZ UDPGothic", "Hiragino Sans", sans-serif',
  mono: '"JetBrains Mono", monospace',
  black: '"Zen Kaku Gothic New", "BIZ UDPGothic", sans-serif',
};
export const TONES = new Proxy(TONES_RAW, {
  get: (t, k) => (t as any)[k as any] ?? (t as any).sky,
}) as typeof TONES_RAW;
