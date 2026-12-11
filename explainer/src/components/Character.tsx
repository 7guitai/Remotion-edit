import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {Line} from '../types';

const FPS = 30;

export const currentLine = (lines: Line[], frame: number): {line: Line | null; idx: number} => {
  let idx = -1;
  for (let i = 0; i < lines.length; i++) if (lines[i].from <= frame) idx = i;
  return {line: idx >= 0 ? lines[idx] : null, idx};
};

// ミニキャラ。ポーズ画像＋口パク（音量から作った mouth 列）＋ぴょこぴょこ
export const Character: React.FC<{
  character: string;
  lines: Line[];
  x: number; // 足元の中心
  y: number; // 足元
  height: number;
  flip?: boolean;
  defaultPose?: string;
  enterAt?: number;
}> = ({character, lines, x, y, height, flip = false, defaultPose = 'idle', enterAt}) => {
  const f = useCurrentFrame();
  const {line, idx} = currentLine(lines, f);
  const pose = line?.pose ?? defaultPose;
  let talking = false;
  if (line) {
    const k = f - line.from;
    if (k >= 0 && k < line.mouth.length) talking = line.mouth[k] === '1';
  }
  // ポーズが変わったとき・hop 指定のときに跳ねる
  const prev = idx > 0 ? lines[idx - 1] : null;
  const changed = line && (!prev || prev.pose !== line.pose || line.fx === 'hop');
  const since = line ? f - line.from : 999;
  const jump = changed ? spring({frame: since, fps: FPS, config: {damping: 9, stiffness: 220, mass: 0.5}}) : 1;
  const hopY = changed ? -Math.sin(Math.min(1, since / 9) * Math.PI) * 34 : 0;
  const squash = changed ? interpolate(jump, [0, 1], [0.9, 1]) : 1;
  const breathe = 1 + Math.sin(f / 13) * 0.012;
  const sway = Math.sin(f / 37) * 1.4;
  const enter = enterAt === undefined ? 1 : spring({frame: f - enterAt, fps: FPS, config: {damping: 12, stiffness: 140}});
  const base = staticFile(`chars/${character}/${pose}.png`);
  const talk = staticFile(`chars/${character}/${pose}_talk.png`);
  const w = height; // 正方形スプライト
  const imgStyle: React.CSSProperties = {
    position: 'absolute',
    inset: 0,
    width: '100%',
    height: '100%',
    objectFit: 'contain',
    filter: 'drop-shadow(0 10px 0 rgba(42,37,32,0.10))',
  };
  return (
    <div
      style={{
        position: 'absolute',
        left: x - w / 2,
        top: y - height + hopY + (1 - enter) * 500,
        width: w,
        height,
        transformOrigin: '50% 100%',
        transform: `scaleX(${(flip ? -1 : 1) * (2 - squash) * (2 - breathe)}) scaleY(${squash * breathe}) rotate(${sway}deg)`,
      }}
    >
      <Img src={base} style={{...imgStyle, opacity: talking ? 0 : 1}} />
      <Img src={talk} style={{...imgStyle, opacity: talking ? 1 : 0}} />
    </div>
  );
};
