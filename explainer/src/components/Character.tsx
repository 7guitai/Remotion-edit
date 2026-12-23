import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {Line} from '../types';
import {rand} from '../lib/anim';
import META from '../charsMeta.json';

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
  blink?: string[]; // まばたき差分(<pose>_blink.png)がある立ち絵
}> = ({character, lines, x, y, height, flip = false, defaultPose = 'idle', enterAt, blink}) => {
  const f = useCurrentFrame();
  const {line, idx} = currentLine(lines, f);
  const pose = line?.pose ?? defaultPose;
  const emote = line?.emote ?? null;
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
  // ポーズ替えは大きく、同じポーズでもセリフの頭で小さく弾む
  // 気持ちごとの動き: 驚く＝ビクッと跳ねて震える、困る＝沈む、喜ぶ＝大きく跳ぶ、ひらめく＝前に乗り出す
  const mood = emote ?? pose;
  const hopH = !changed ? 12 : mood === 'cheer' || mood === 'wave' ? 58 : mood === 'surprise' ? 46 : mood === 'trouble' ? 14 : 34;
  const hopLen = changed && mood === 'surprise' ? 7 : changed ? 9 : 8;
  let hopY = -Math.sin(Math.min(1, Math.max(0, since) / hopLen) * Math.PI) * hopH;
  let shakeX = 0;
  if (changed && mood === 'surprise' && since < 16) shakeX = Math.sin(since * 2.2) * (16 - since) * 0.7;
  if (mood === 'trouble') hopY += interpolate(since, [0, 14], [0, 22], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const squash = changed ? interpolate(jump, [0, 1], [mood === 'cheer' || mood === 'surprise' ? 0.84 : 0.9, 1]) : 1;
  const lean = changed && mood === 'finger' ? interpolate(since, [0, 6, 18], [0, 4, 2], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : mood === 'finger' ? 2 : 0;
  const slump = mood === 'trouble' ? 0.975 : 1;
  const breathe = 1 + Math.sin(f / 13) * 0.012;
  let sway = Math.sin(f / 37) * 1.4;
  let jitterY = 0;
  if (emote === 'think') sway = -4 + Math.sin(f / 20) * 1.5;
  if (emote === 'wave') sway = Math.sin(f / 4) * 4;
  if (emote === 'trouble') jitterY = since < 20 ? Math.sin(since * 2.5) * 3 : 0;
  if (emote === 'smug') sway = 3 + Math.sin(f / 25) * 1;
  const enter = enterAt === undefined ? 1 : spring({frame: f - enterAt, fps: FPS, config: {damping: 12, stiffness: 140}});
  const base = staticFile(`chars/${character}/${pose}.png`);
  const talk = staticFile(`chars/${character}/${pose}_talk.png`);
  // まばたき: 3〜6秒ごとに4フレーム
  const canBlink = (blink ?? ((META as Record<string, {blink: string[]}>)[character]?.blink ?? [])).includes(pose);
  const per = 120;
  const k = Math.floor(f / per);
  const off = 10 + Math.floor(rand(k * 7.13 + 1) * 90);
  const bf = f - k * per - off;
  const blinking = canBlink && bf >= 0 && bf < 4;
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
        left: x - w / 2 + shakeX,
        top: y - height + hopY + jitterY + (1 - enter) * 500,
        width: w,
        height,
        transformOrigin: '50% 100%',
        transform: `scaleX(${(flip ? -1 : 1) * (2 - squash) * (2 - breathe)}) scaleY(${squash * breathe * slump}) rotate(${sway + lean}deg)`,
      }}
    >
      <Img src={base} style={{...imgStyle, opacity: !talking && !blinking ? 1 : 0}} />
      <Img src={talk} style={{...imgStyle, opacity: talking && !blinking ? 1 : 0}} />
      {canBlink ? <Img src={staticFile(`chars/${character}/${pose}_blink.png`)} style={{...imgStyle, opacity: !talking && blinking ? 1 : 0}} /> : null}
      {canBlink ? <Img src={staticFile(`chars/${character}/${pose}_talk_blink.png`)} style={{...imgStyle, opacity: talking && blinking ? 1 : 0}} /> : null}
      {emote ? <Emote kind={emote} since={since} f={f} flip={flip} /> : null}
    </div>
  );
};

// 立ち絵のない気持ちを、頭のまわりのマークで出す（座標は1024四方の立ち絵基準）
const Emote: React.FC<{kind: string; since: number; f: number; flip: boolean}> = ({kind, since, f, flip}) => {
  const p = spring({frame: since, fps: FPS, config: {damping: 10, stiffness: 180}});
  const ink = '#3A3029';
  const wrap = (children: React.ReactNode) => (
    <svg viewBox="0 0 1024 1024" style={{position: 'absolute', inset: 0, width: '100%', height: '100%', overflow: 'visible', transform: flip ? 'scaleX(-1)' : undefined}}>
      {children}
    </svg>
  );
  if (kind === 'think') {
    const b = Math.sin(f / 9) * 6;
    return wrap(
      <g opacity={p} transform={`translate(0 ${b})`}>
        <text x={700} y={170} fontSize={130} fontWeight={900} fontFamily="MPRounded" fill="#A98BFF" stroke={ink} strokeWidth={8} paintOrder="stroke" transform={`rotate(12 700 170) scale(${p})`} style={{transformOrigin: '700px 170px'}}>?</text>
        <text x={790} y={250} fontSize={80} fontWeight={900} fontFamily="MPRounded" fill="#A98BFF" stroke={ink} strokeWidth={6} paintOrder="stroke" transform="rotate(20 790 250)">?</text>
      </g>,
    );
  }
  if (kind === 'trouble') {
    const drip = Math.min(1, since / 24) * 26;
    return wrap(
      <g opacity={p}>
        <path d={`M690 ${200 + drip} C670 ${240 + drip} 668 ${275 + drip} 690 ${285 + drip} C712 ${275 + drip} 710 ${240 + drip} 690 ${200 + drip} Z`} fill="#8FD0FF" stroke={ink} strokeWidth={6} />
        <path d={`M300 210 l40 18 M296 250 l44 4`} stroke={ink} strokeWidth={7} strokeLinecap="round" />
      </g>,
    );
  }
  if (kind === 'smug' || kind === 'wave') {
    const tw = (o: number) => 0.6 + 0.4 * Math.abs(Math.sin((f + o) / 6));
    const star = (x: number, y: number, r: number, o: number) => (
      <path transform={`translate(${x} ${y}) scale(${(r / 10) * tw(o) * p})`} d="M0 -10 C1 -2 2 -1 10 0 C2 1 1 2 0 10 C-1 2 -2 1 -10 0 C-2 -1 -1 -2 0 -10Z" fill="#FFE14D" stroke={ink} strokeWidth={0.9} />
    );
    return wrap(<g>{star(720, 140, 46, 0)}{star(300, 180, 34, 7)}{star(780, 280, 26, 13)}</g>);
  }
  if (kind === 'finger') {
    return wrap(
      <g opacity={p} transform={`translate(720 180) scale(${p}) rotate(10)`}>
        <text x={0} y={0} fontSize={140} fontWeight={900} fontFamily="MPRounded" fill="#FF7F6E" stroke={ink} strokeWidth={8} paintOrder="stroke">!</text>
      </g>,
    );
  }
  return null;
};
