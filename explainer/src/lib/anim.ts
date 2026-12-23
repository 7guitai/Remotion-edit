import {Easing, interpolate, spring} from 'remotion';

export const FPS = 30;

// ポップイン（0→1、少しオーバーシュート）
export const pop = (frame: number, at: number, damping = 11, stiffness = 170) =>
  frame < at ? 0 : spring({frame: frame - at, fps: FPS, config: {damping, stiffness, mass: 0.6}});

export const fadeIn = (frame: number, at: number, len = 8) =>
  interpolate(frame, [at, at + len], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

export const slide = (frame: number, at: number, len = 14) =>
  interpolate(frame, [at, at + len], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

// 決定的な疑似乱数
export const rand = (seed: number) => {
  const x = Math.sin(seed * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};

// keys から現在の状態を求める
export const stateAt = <T extends {at: number}>(keys: T[], frame: number): T | null => {
  let cur: T | null = null;
  for (const k of keys) if (k.at <= frame) cur = k;
  return cur;
};

// i 番目の項目が初めて表示されたフレーム（reveal の変化から）
export const revealFrame = (
  keys: {at: number; reveal?: number}[],
  i: number,
  total: number,
  stagger = 5,
): number => {
  let prev = 0;
  for (const k of keys) {
    const r = k.reveal ?? total;
    if (r > i) {
      const firstNew = Math.max(prev, 0);
      return k.at + Math.max(0, i - firstNew) * stagger;
    }
    prev = Math.max(prev, r);
  }
  return Number.POSITIVE_INFINITY;
};
