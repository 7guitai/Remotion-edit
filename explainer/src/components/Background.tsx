import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, THEMES} from '../theme';
import {rand} from '../lib/anim';

// 淡いクリーム地＋ドット＋ゆっくり動くぼかし光＋キラキラ
export const Background: React.FC<{theme?: string | null; glowX?: number}> = ({theme, glowX = 620}) => {
  const f = useCurrentFrame();
  const t = THEMES[theme ?? 'mustard'] ?? THEMES.mustard;
  const drift = (f % 600) / 600;
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          backgroundImage: `radial-gradient(${C.dot} 3.2px, transparent 3.6px)`,
          backgroundSize: '44px 44px',
          backgroundPosition: `${(f * 0.35) % 44}px ${(f * 0.2) % 44}px`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: glowX - 520 + Math.sin(f / 70) * 40,
          top: 80 + Math.cos(f / 90) * 30,
          width: 1040,
          height: 760,
          borderRadius: '50%',
          background: `radial-gradient(closest-side, ${t.glowA}EE, ${t.glowA}00)`,
          filter: 'blur(30px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: glowX - 200 + Math.cos(f / 60) * 60,
          top: 360 + Math.sin(f / 80) * 40,
          width: 760,
          height: 560,
          borderRadius: '50%',
          background: `radial-gradient(closest-side, ${t.glowB}CC, ${t.glowB}00)`,
          filter: 'blur(36px)',
        }}
      />
      {new Array(14).fill(0).map((_, i) => {
        const x = rand(i + 1) * 1920;
        const y = ((rand(i + 50) * 1080 - f * (0.25 + rand(i + 9) * 0.4) - drift) % 1080 + 1080) % 1080;
        const s = 10 + rand(i + 3) * 16;
        const tw = 0.35 + 0.65 * Math.abs(Math.sin(f / (18 + rand(i) * 20) + i));
        return <Sparkle key={i} x={x} y={y} size={s} opacity={tw * 0.75} color={i % 3 === 0 ? '#FFFFFF' : t.glowA} />;
      })}
    </AbsoluteFill>
  );
};

export const Sparkle: React.FC<{x: number; y: number; size: number; opacity: number; color: string; rot?: number}> = ({
  x,
  y,
  size,
  opacity,
  color,
  rot = 0,
}) => (
  <svg
    width={size * 2}
    height={size * 2}
    viewBox="-10 -10 20 20"
    style={{position: 'absolute', left: x - size, top: y - size, opacity, transform: `rotate(${rot}deg)`}}
  >
    <path d="M0 -10 C1 -2 2 -1 10 0 C2 1 1 2 0 10 C-1 2 -2 1 -10 0 C-2 -1 -1 -2 0 -10Z" fill={color} stroke="#2A2520" strokeWidth={0.6} />
  </svg>
);
