import React from 'react';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame} from 'remotion';
import {C, FONT, outlined} from '../theme';
import {IntroCard, Line, Scene} from '../types';
import {pop, rand} from '../lib/anim';
import {Character} from '../components/Character';
import {Rich} from '../components/Subtitle';
import {Icon} from '../visuals/common';
import {Sparkle} from '../components/Background';

const lighten = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  const r = (n >> 16) & 255,
    g = (n >> 8) & 255,
    b = n & 255;
  const m = (x: number) => Math.round(x + (255 - x) * a);
  return `rgb(${m(r)},${m(g)},${m(b)})`;
};

export const Pattern: React.FC<{pattern: string; color: string; local: number}> = ({pattern, color, local}) => {
  const light = lighten(color, 0.35);
  if (pattern === 'sunburst') {
    const rays = 24;
    const stops = new Array(rays)
      .fill(0)
      .map((_, i) => `${i % 2 ? light : color} ${(i * 360) / rays}deg ${((i + 1) * 360) / rays}deg`)
      .join(',');
    return (
      <AbsoluteFill style={{overflow: 'hidden', background: color}}>
        <div style={{position: 'absolute', left: -540, top: -960, width: 3000, height: 3000, background: `conic-gradient(${stops})`, transform: `rotate(${local * 0.5}deg)`}} />
        <AbsoluteFill style={{background: `radial-gradient(circle at 50% 50%, ${light}AA 0%, transparent 45%)`}} />
      </AbsoluteFill>
    );
  }
  if (pattern === 'stripes') {
    // 大きめの板を斜めにして、1周期ずつ流す（継ぎ目が出ない）
    return (
      <AbsoluteFill style={{overflow: 'hidden', background: light}}>
        <div
          style={{
            position: 'absolute',
            left: -1200,
            top: -1200,
            width: 4320,
            height: 3480,
            background: `repeating-linear-gradient(90deg, ${color} 0 70px, ${light} 70px 140px)`,
            transform: `rotate(-35deg) translateX(${(local * 4) % 140}px)`,
            transformOrigin: '50% 50%',
          }}
        />
      </AbsoluteFill>
    );
  }
  if (pattern === 'dots') {
    return (
      <AbsoluteFill
        style={{
          background: color,
          backgroundImage: `radial-gradient(${light} 22px, transparent 24px)`,
          backgroundSize: '96px 96px',
          backgroundPosition: `${local * 2}px ${local * 1.2}px`,
        }}
      />
    );
  }
  if (pattern === 'zoom') {
    const lines = 70;
    return (
      <AbsoluteFill style={{background: light, overflow: 'hidden'}}>
        <svg width={1920} height={1080} viewBox="-960 -540 1920 1080" style={{position: 'absolute', inset: 0}}>
          {new Array(lines).fill(0).map((_, i) => {
            const a = (i / lines) * Math.PI * 2 + rand(i + Math.floor(local / 2)) * 0.05;
            const r0 = 330 + rand(i * 7 + Math.floor(local / 2)) * 120;
            const wdt = 6 + rand(i * 3) * 16;
            const x0 = Math.cos(a) * r0,
              y0 = Math.sin(a) * r0;
            const x1 = Math.cos(a) * 1400,
              y1 = Math.sin(a) * 1400;
            const nx = -Math.sin(a) * wdt,
              ny = Math.cos(a) * wdt;
            return <path key={i} d={`M${x0} ${y0} L${x1 + nx} ${y1 + ny} L${x1 - nx} ${y1 - ny}Z`} fill={color} />;
          })}
        </svg>
      </AbsoluteFill>
    );
  }
  // confetti
  return (
    <AbsoluteFill style={{background: color, overflow: 'hidden'}}>
      {new Array(60).fill(0).map((_, i) => {
        const x = rand(i) * 1920;
        const y = ((rand(i + 100) * 1300 + local * (6 + rand(i + 7) * 8)) % 1300) - 120;
        const cols = [C.yellow, C.white, C.pink, C.sky, C.leaf, C.coral];
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: 18 + rand(i + 3) * 18,
              height: 10 + rand(i + 4) * 10,
              background: cols[i % cols.length],
              transform: `rotate(${local * (3 + rand(i) * 6) + i * 40}deg)`,
              border: '2px solid rgba(42,37,32,0.5)',
              borderRadius: 3,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const CardView: React.FC<{card: IntroCard; character: string; lines: Line[]; idx: number}> = ({card, character, lines, idx}) => {
  const f = useCurrentFrame(); // Sequence 内のローカル
  const s = spring({frame: f, fps: 30, config: {damping: 9, stiffness: 200, mass: 0.55}});
  const rows = card.text.split('\n');
  const longest = Math.max(...rows.map((r) => r.replace(/[{}]/g, '').length));
  const fs = Math.min(card.clip ? 160 : 210, Math.floor(1100 / Math.max(2, longest)));
  const tilt = idx % 2 ? 3 : -3;
  const shakeX = f < 8 ? Math.sin(f * 2.4) * (8 - f) * 1.6 : 0;
  const left = idx % 2 === 0;
  return (
    <AbsoluteFill>
      <Pattern pattern={card.pattern} color={card.color} local={f + idx * 30} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `translateX(${shakeX}px)`}}>
        <div style={{transform: `scale(${interpolate(s, [0, 1], [2.2, 1])}) rotate(${tilt * s}deg)`, opacity: Math.min(1, f / 3), display: 'flex', flexDirection: 'column', alignItems: 'center', marginTop: -60, marginLeft: left ? -300 : 300}}>
          {card.image ? <Icon name={card.image} size={260} style={{marginBottom: -10}} /> : null}
          {card.clip ? (
            <div style={{position: 'relative', width: 520, height: 293, marginBottom: 26, transform: `rotate(${-tilt * 1.3}deg)`}}>
            <div style={{position: 'absolute', inset: 0, border: `7px solid ${C.navy}`, borderRadius: 18, overflow: 'hidden', background: C.navy, boxShadow: '10px 12px 0 rgba(34,48,92,0.35)'}}>
              {card.clip.endsWith('.mp4') ? (
                <OffthreadVideo src={staticFile(card.clip)} startFrom={Math.round((card.clipStart ?? 0) * 30)} muted style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: card.clipPos ?? '50% 50%'}} />
              ) : (
                <Img src={staticFile(card.clip)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
              )}
            </div>
              {card.clipLabel ? (
                <div style={{position: 'absolute', left: -34, top: -38, transform: 'rotate(-4deg)', whiteSpace: 'nowrap', background: C.coral, color: C.white, fontFamily: FONT.round, fontWeight: 900, fontSize: 40, padding: '4px 18px', borderRadius: 12, border: `4px solid ${C.navy}`, boxShadow: '4px 5px 0 rgba(34,48,92,0.35)'}}>{card.clipLabel}</div>
              ) : null}
            </div>
          ) : null}
          {rows.map((r, i) => (
            <div key={i} style={{fontFamily: FONT.round, fontWeight: 900, fontSize: fs, lineHeight: 1.12, color: card.textColor, ...outlined(C.navy, Math.round(fs * 0.17)), filter: 'drop-shadow(0 12px 0 rgba(34,48,92,0.4))', whiteSpace: 'nowrap'}}>
              <Rich text={r} />
            </div>
          ))}
          {card.sub ? (
            <div style={{marginTop: 18, background: C.navy, color: C.white, fontFamily: FONT.round, fontWeight: 900, fontSize: 56, padding: '8px 34px', borderRadius: 999, transform: `scale(${pop(f, 6)})`}}>
              <Rich text={card.sub} />
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
      {[0, 1, 2, 3].map((i) => (
        <Sparkle key={i} x={300 + rand(i + idx * 9) * 1300} y={140 + rand(i + 5 + idx) * 700} size={26 + rand(i) * 20} opacity={Math.max(0, Math.sin((f + i * 5) / 6))} color={C.white} rot={f * 3} />
      ))}
      <Character character={character} lines={lines} x={left ? 1500 : 420} y={1110} height={760} flip={!left} enterAt={0} />
    </AbsoluteFill>
  );
};

export const Intro: React.FC<{scene: Scene; character: string}> = ({scene, character}) => {
  const cards = scene.cards ?? [];
  return (
    <AbsoluteFill>
      {cards.map((c, i) => {
        // カード内のキャラ用に、ローカル時間に直したライン
        const lines: Line[] = scene.lines
          .filter((l) => l.from >= c.from && l.from < c.from + c.dur)
          .map((l) => ({...l, from: l.from - c.from}));
        const fallback: Line[] = lines.length ? lines : [{from: 0, dur: c.dur, text: '', pose: c.pose, mouth: '', visual: null}];
        return (
          <Sequence key={i} from={c.from - scene.from} durationInFrames={c.dur} layout="none">
            <CardView card={c} character={character} lines={fallback.map((l) => ({...l, pose: c.pose, emote: c.emote}))} idx={i} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
