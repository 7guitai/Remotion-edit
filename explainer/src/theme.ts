export const C = {
  bg: '#FFF7E6',
  dot: '#F1DFC0',
  ink: '#2A2520',
  navy: '#22305C',
  white: '#FFFFFF',
  mustard: '#F5B83D',
  leaf: '#5DB873',
  sky: '#5AAEF0',
  coral: '#FF7F6E',
  pink: '#FF9EC0',
  lilac: '#A98BFF',
  cream: '#FFFDF7',
  yellow: '#FFE14D',
  gray: '#8C857B',
};

// 章ごとに背景のぼかし光の色を変える
export const THEMES: Record<string, {glowA: string; glowB: string; accent: string; tag: string}> = {
  mustard: {glowA: '#FFD978', glowB: '#FFB38A', accent: C.mustard, tag: '#E39B13'},
  leaf: {glowA: '#A8E6B5', glowB: '#D7F59A', accent: C.leaf, tag: '#3C9A55'},
  sky: {glowA: '#A9D8FF', glowB: '#C9C2FF', accent: C.sky, tag: '#2F86D0'},
  coral: {glowA: '#FFB4A8', glowB: '#FFD6A0', accent: C.coral, tag: '#E2574A'},
  lilac: {glowA: '#D3C4FF', glowB: '#FFC4E1', accent: C.lilac, tag: '#7B5CE0'},
};

export const FONT = {
  round: '"MPRounded", "Rounded Mplus 1c", sans-serif',
  dela: '"Dela", "MPRounded", sans-serif',
};

// 極太の白抜き文字（字幕・カード共通）
export const outlined = (stroke: string, width: number): React.CSSProperties => ({
  WebkitTextStroke: `${width}px ${stroke}`,
  paintOrder: 'stroke fill',
});
