import React from 'react';
import {interpolate, spring, useCurrentFrame} from 'remotion';
import {C, FONT, outlined} from '../theme';
import {Line} from '../types';
import {currentLine} from './Character';

// {語} を強調色にする
export const Rich: React.FC<{text: string; hi?: string}> = ({text, hi = C.yellow}) => {
  const parts = text.split(/(\{[^}]+\})/g).filter(Boolean);
  return (
    <>
      {parts.map((p, i) =>
        p.startsWith('{') ? (
          <span key={i} style={{color: hi}}>
            {p.slice(1, -1)}
          </span>
        ) : (
          <span key={i}>{p}</span>
        ),
      )}
    </>
  );
};

export const Subtitle: React.FC<{lines: Line[]; bottom?: number; size?: number; maxWidth?: number; left?: number}> = ({
  lines,
  bottom = 46,
  size = 66,
  maxWidth = 1640,
  left,
}) => {
  const f = useCurrentFrame();
  const {line} = currentLine(lines, f);
  if (!line || !line.text) return null;
  const k = f - line.from;
  if (k > line.dur + (line.silent ? 0 : 12)) return null;
  const s = spring({frame: k, fps: 30, config: {damping: 14, stiffness: 260, mass: 0.5}});
  const sc = interpolate(s, [0, 1], [0.9, 1]);
  const rows = line.text.split('\n');
  const longest = Math.max(...rows.map((r) => r.replace(/[{}]/g, '').length));
  const fs = Math.min(size, Math.floor((maxWidth - 40) / Math.max(1, longest)));
  return (
    <div
      style={{
        position: 'absolute',
        left: left ?? (1920 - maxWidth) / 2,
        width: maxWidth,
        bottom,
        display: 'flex',
        justifyContent: 'center',
        transform: `scale(${sc})`,
        transformOrigin: '50% 100%',
        opacity: s,
      }}
    >
      <div
        style={{
          fontFamily: FONT.round,
          fontWeight: 900,
          fontSize: fs,
          lineHeight: 1.22,
          color: C.white,
          textAlign: 'center',
          letterSpacing: 1,
          ...outlined(C.navy, Math.round(fs * 0.24)),
          filter: 'drop-shadow(0 5px 0 rgba(34,48,92,0.35))',
        }}
      >
        {rows.map((r, i) => (
          <div key={i}>
            <Rich text={r} />
          </div>
        ))}
      </div>
    </div>
  );
};
