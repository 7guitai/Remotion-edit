import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {C, FONT, THEMES, outlined} from '../theme';
import {Scene} from '../types';
import {pop, rand, slide} from '../lib/anim';
import {Background, Sparkle} from '../components/Background';
import {Character, currentLine} from '../components/Character';
import {Rich, Subtitle} from '../components/Subtitle';
import {Visual} from '../visuals';
import {Icon} from '../visuals/common';
import {Pattern} from './Intro';

const th = (scene: Scene) => THEMES[scene.theme ?? 'mustard'] ?? THEMES.mustard;

// 章タグ（左上）
export const ChapterTag: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  if (!scene.chapter) return null;
  const t = th(scene);
  const s = slide(f, 0, 12);
  return (
    <div style={{position: 'absolute', left: 36, top: 30, display: 'flex', alignItems: 'center', transform: `translateX(${(s - 1) * 400}px)`}}>
      <div style={{background: t.tag, color: C.white, fontFamily: FONT.dela, fontSize: 34, padding: '6px 20px', borderRadius: '18px 0 0 18px', border: `4px solid ${C.ink}`, borderRight: 'none'}}>
        {String(scene.chapter.num).padStart(2, '0')}
      </div>
      <div style={{background: C.cream, color: C.ink, fontFamily: FONT.round, fontWeight: 900, fontSize: 34, padding: '6px 24px', borderRadius: '0 18px 18px 0', border: `4px solid ${C.ink}`}}>
        {scene.chapter.title}
      </div>
    </div>
  );
};

// 図を左、キャラを右（ほぼ全編これ）
export const Side: React.FC<{scene: Scene; character: string}> = ({scene, character}) => {
  const f = useCurrentFrame();
  const {line} = currentLine(scene.lines, f);
  const vis = scene.visuals.filter((v) => f >= v.from && f < v.to);
  const fx = line?.fx;
  const since = line ? f - line.from : 99;
  const shake = fx === 'shake' && since < 14 ? Math.sin(since * 2.2) * (14 - since) * 1.3 : 0;
  const zoom = fx === 'zoom' ? interpolate(spring({frame: since, fps: 30, config: {damping: 12}}), [0, 1], [1.12, 1.04]) : 1;
  // solo: キャラを右へ逃がして図を中央に（動画クリップの比較など）。close: キャラのアップ（山場のリアクション）
  const {idx} = currentLine(scene.lines, f);
  const prevFx = idx > 0 ? scene.lines[idx - 1]?.fx : undefined;
  const ease = (on: boolean, was: boolean) => {
    const k = spring({frame: since, fps: 30, config: {damping: 14, stiffness: 120}});
    return on ? (was ? 1 : k) : was ? 1 - k : 0;
  };
  const solo = line ? ease(fx === 'solo', prevFx === 'solo') : 0;
  const close = line ? ease(fx === 'close', prevFx === 'close') : 0;
  return (
    <AbsoluteFill>
      <Background theme={scene.theme} glowX={640} />
      <AbsoluteFill style={{transform: `translateX(${shake}px) scale(${zoom})`, transformOrigin: '35% 45%'}}>
        <div style={{position: 'absolute', left: 50, top: 100, width: 1200, height: 740, transform: `translateX(${solo * 310}px) scale(${1 + solo * 0.1})`, opacity: 1 - close * 0.45}}>
          {vis.map((v, i) => (
            <div key={i} style={{position: 'absolute', inset: 0}}>
              <Visual v={v} w={1200} h={740} theme={scene.theme} />
            </div>
          ))}
        </div>
        <AbsoluteFill style={{transform: `translateX(${solo * 620 - close * 170}px) scale(${1 + close * 0.42})`, transformOrigin: '1590px 330px'}}>
          <Character character={character} lines={scene.lines} x={1590} y={1090} height={900} />
        </AbsoluteFill>
      </AbsoluteFill>
      <ChapterTag scene={scene} />
      <Subtitle lines={scene.lines} left={30} maxWidth={1340} />
    </AbsoluteFill>
  );
};

// 見出し（斜めストライプの帯）
export const Heading: React.FC<{scene: Scene; character: string}> = ({scene, character}) => {
  const f = useCurrentFrame();
  const t = th(scene);
  const band = slide(f, 2, 12);
  const num = pop(f, 8, 8, 200);
  const title = spring({frame: f - 12, fps: 30, config: {damping: 12, stiffness: 180}});
  return (
    <AbsoluteFill>
      <Background theme={scene.theme} glowX={900} />
      <div
        style={{
          position: 'absolute',
          left: -200,
          right: -200,
          top: 330,
          height: 330,
          transform: `translateX(${(1 - band) * -2400}px) rotate(-4deg)`,
          background: `repeating-linear-gradient(-45deg, ${t.accent} 0 40px, ${t.glowA} 40px 80px)`,
          borderTop: `8px solid ${C.ink}`,
          borderBottom: `8px solid ${C.ink}`,
          backgroundPosition: `${f * 2}px 0`,
        }}
      />
      <div style={{position: 'absolute', left: 140, top: 300, transform: `scale(${num}) rotate(-8deg)`, width: 300, height: 300, borderRadius: '50%', background: C.navy, border: `10px solid ${C.white}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 0 8px ${C.ink}`}}>
        <div style={{fontFamily: FONT.round, fontWeight: 900, fontSize: 44, color: C.yellow}}>{scene.num ? 'PART' : ''}</div>
        <div style={{fontFamily: FONT.dela, fontSize: 150, color: C.white, lineHeight: 1}}>{String(scene.num ?? '').padStart(2, '0')}</div>
      </div>
      <div style={{position: 'absolute', left: 500, top: 395, width: 1000, transform: `translateX(${(1 - title) * 300}px)`, opacity: title}}>
        <div style={{fontFamily: FONT.round, fontWeight: 900, fontSize: Math.min(130, 1000 / Math.max(3, (scene.title ?? '').length)), color: C.white, ...outlined(C.navy, 26), lineHeight: 1.1, whiteSpace: 'nowrap'}}>
          <Rich text={scene.title ?? ''} />
        </div>
      </div>
      {[0, 1, 2, 3, 4].map((i) => (
        <Sparkle key={i} x={520 + rand(i + (scene.num ?? 0)) * 900} y={240 + rand(i + 7) * 520} size={22 + rand(i + 2) * 18} opacity={Math.max(0, Math.sin((f + i * 6) / 7))} color={C.white} rot={f * 2} />
      ))}
      <Character character={character} lines={scene.lines} x={1640} y={1080} height={700} enterAt={4} />
      <Subtitle lines={scene.lines} />
    </AbsoluteFill>
  );
};

// タイトルカード（イントロの最後）
export const Title: React.FC<{scene: Scene; character: string; channel: string}> = ({scene, character, channel}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: 30, config: {damping: 10, stiffness: 160}});
  const rows = (scene.title ?? '').split('\n');
  const longest = Math.max(...rows.map((r) => r.replace(/[{}]/g, '').length));
  const fs = Math.min(150, Math.floor(1250 / Math.max(3, longest)));
  return (
    <AbsoluteFill>
      <Pattern pattern="sunburst" color={C.mustard} local={f} />
      <div style={{position: 'absolute', left: 70, top: 70, background: C.navy, color: C.white, fontFamily: FONT.round, fontWeight: 900, fontSize: 42, padding: '10px 30px', borderRadius: 999, transform: `scale(${pop(f, 4)})`}}>
        {channel}
      </div>
      <div style={{position: 'absolute', left: 80, top: 230, width: 1300, transform: `scale(${interpolate(s, [0, 1], [0.6, 1])}) rotate(${-2 * s}deg)`, transformOrigin: '30% 50%', opacity: Math.min(1, f / 4)}}>
        {rows.map((r, i) => (
          <div key={i} style={{fontFamily: FONT.round, fontWeight: 900, fontSize: fs, color: C.white, lineHeight: 1.18, ...outlined(C.navy, Math.round(fs * 0.17)), filter: 'drop-shadow(0 12px 0 rgba(34,48,92,0.4))', whiteSpace: 'nowrap'}}>
            <Rich text={r} />
          </div>
        ))}
        {scene.sub ? (
          <div style={{display: 'inline-block', marginTop: 26, background: C.white, color: C.navy, fontFamily: FONT.round, fontWeight: 900, fontSize: 52, padding: '8px 30px', borderRadius: 18, border: `6px solid ${C.navy}`, transform: `scale(${pop(f, 10)})`}}>
            <Rich text={scene.sub} hi={C.coral} />
          </div>
        ) : null}
      </div>
      <Character character={character} lines={scene.lines} x={1580} y={1100} height={820} enterAt={2} />
      <Subtitle lines={scene.lines} />
    </AbsoluteFill>
  );
};

// キャラが大きく話す（あいさつ・まとめ）
export const BigTalk: React.FC<{scene: Scene; character: string; outro?: boolean}> = ({scene, character, outro}) => {
  const f = useCurrentFrame();
  const endAt = outro && scene.lines.length >= 2 ? scene.lines[scene.lines.length - 2].from : Infinity;
  // 終了画面が出たら、それまでの図は消す（重なって読めなくなるので）
  const vis = scene.visuals.filter((v) => f >= v.from && f < Math.min(v.to, endAt));
  const endP = outro ? slide(f, endAt, 16) : 0;
  const hasVis = vis.length > 0 || endP > 0;
  const zoom = interpolate(f, [0, scene.dur], [1.04, 1.12]);
  return (
    <AbsoluteFill>
      {scene.bg ? (
        <AbsoluteFill style={{overflow: 'hidden'}}>
          <Img src={staticFile(scene.bg)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})`, filter: 'blur(3px) saturate(1.05)'}} />
          <AbsoluteFill style={{background: 'rgba(255,248,232,0.35)'}} />
        </AbsoluteFill>
      ) : (
        <Background theme={scene.theme} glowX={hasVis ? 640 : 960} />
      )}
      {vis.map((v, i) => (
        <div key={i} style={{position: 'absolute', left: 60, top: 110, width: 1080, height: 700}}>
          <Visual v={v} w={1080} h={700} theme={scene.theme} />
        </div>
      ))}
      <Character character={character} lines={scene.lines} x={hasVis ? 1520 : 960} y={1150} height={hasVis ? 900 : 1020} enterAt={0} />
      {outro && f >= endAt ? <EndScreen at={endAt} next={scene.next ?? undefined} /> : null}
      {hasVis ? <Subtitle lines={scene.lines} left={30} maxWidth={1340} /> : <Subtitle lines={scene.lines} />}
    </AbsoluteFill>
  );
};

// 終了画面: YouTube の終了画面（動画カード・登録ボタン）を置く場所をあけておく
const EndScreen: React.FC<{at: number; next?: string}> = ({at, next}) => {
  const f = useCurrentFrame();
  const a = pop(f, at, 11, 170);
  const b = pop(f, at + 8, 11, 170);
  return (
    <>
      <div style={{position: 'absolute', left: 100, top: 120, transform: `scale(${a})`, transformOrigin: '30% 50%'}}>
        <div style={{fontFamily: FONT.round, fontWeight: 900, fontSize: 54, color: C.navy, marginBottom: 12, ...outlined(C.white, 10)}}>つぎの実験はこちら ▼</div>
        <div style={{width: 800, height: 450, borderRadius: 26, border: `7px dashed ${C.ink}`, background: 'rgba(255,255,255,0.55)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 18}}>
          {next ? (
            <div style={{fontFamily: FONT.round, fontWeight: 900, fontSize: 50, lineHeight: 1.3, color: C.navy, textAlign: 'center', padding: '0 40px', whiteSpace: 'pre-line'}}>
              <Rich text={next} hi={C.coral} />
            </div>
          ) : null}
          <Icon name="play" size={next ? 120 : 170} />
        </div>
      </div>
      <div style={{position: 'absolute', left: 130, top: 770, display: 'flex', alignItems: 'center', gap: 18, transform: `scale(${b})`, transformOrigin: '20% 50%', background: C.cream, border: `6px solid ${C.ink}`, borderRadius: 30, padding: '12px 30px', boxShadow: `10px 12px 0 ${C.ink}33`}}>
        <Icon name="heart" size={86} />
        <div style={{fontFamily: FONT.round, fontWeight: 900, fontSize: 54, color: C.coral}}>チャンネル登録</div>
        <div style={{fontFamily: FONT.round, fontWeight: 800, fontSize: 34, color: C.ink}}>で つぎの実験も見られます</div>
      </div>
    </>
  );
};
