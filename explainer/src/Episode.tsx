import React from 'react';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Scene, Timeline} from './types';
import {ensureFonts} from './fonts';
import {Intro} from './scenes/Intro';
import {BigTalk, Heading, Side, Title} from './scenes/Scenes';
import {C, FONT, outlined} from './theme';
import {currentLine} from './components/Character';

ensureFonts();

// タイムラインは絶対フレーム。シーン内はローカルフレームで描くので変換する
const localize = (s: Scene): Scene => {
  const o = s.from;
  return {
    ...s,
    from: 0,
    lines: s.lines.map((l) => ({...l, from: l.from - o})),
    visuals: s.visuals.map((v) => ({...v, from: v.from - o, to: v.to - o, keys: v.keys.map((k) => ({...k, at: k.at - o}))})),
    cards: s.cards?.map((c) => ({...c, from: c.from - o})),
  };
};

const SceneView: React.FC<{scene: Scene; tl: Timeline}> = ({scene, tl}) => {
  switch (scene.template) {
    case 'intro':
      return <Intro scene={scene} character={tl.character} />;
    case 'title':
      return <Title scene={scene} character={tl.character} channel={tl.channel} />;
    case 'heading':
      return <Heading scene={scene} character={tl.character} />;
    case 'bigtalk':
      return <BigTalk scene={scene} character={tl.character} />;
    case 'outro':
      return <BigTalk scene={scene} character={tl.character} outro />;
    default:
      return <Side scene={scene} character={tl.character} />;
  }
};

// シーンの切れ目を隠すワイプ
const Wipe: React.FC<{color: string}> = ({color}) => {
  const f = useCurrentFrame(); // 0..14、7 で画面全体を覆う
  const x = interpolate(f, [0, 7, 14], [-2400, -200, 2200]);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div style={{position: 'absolute', top: -300, left: x, width: 2400, height: 1700, background: color, transform: 'skewX(-18deg)', borderLeft: `14px solid ${C.ink}`, borderRight: `14px solid ${C.ink}`}} />
      <div style={{position: 'absolute', top: -300, left: x + 300, width: 160, height: 1700, background: C.white, opacity: 0.55, transform: 'skewX(-18deg)'}} />
    </AbsoluteFill>
  );
};

// 「えっ！？」のような大きなスタンプ
const Stamp: React.FC<{text: string; color: string; idx: number}> = ({text, color, idx}) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 5, 9], [2.6, 0.92, 1], {extrapolateRight: 'clamp'});
  const o = interpolate(f, [0, 3, 32, 40], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  const left = idx % 2 === 0;
  return (
    <div style={{position: 'absolute', top: 120, left: left ? 760 : 980, transform: `scale(${s}) rotate(${left ? -10 : 9}deg)`, opacity: o}}>
      <div style={{fontFamily: FONT.round, fontWeight: 900, fontSize: 150, color, ...outlined(C.navy, 28), filter: 'drop-shadow(0 10px 0 rgba(34,48,92,0.4))', whiteSpace: 'nowrap'}}>{text}</div>
    </div>
  );
};

const Progress: React.FC<{tl: Timeline}> = ({tl}) => {
  const f = useCurrentFrame();
  const chapters = tl.scenes.filter((s) => s.template === 'heading');
  const p = f / tl.durationInFrames;
  const introEnd = tl.scenes.find((s) => s.template !== 'intro' && s.template !== 'title')?.from ?? 0;
  if (f < introEnd) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 10, background: 'rgba(42,37,32,0.10)'}}>
      <div style={{width: `${p * 100}%`, height: '100%', background: C.mustard}} />
      {chapters.map((c, i) => (
        <div key={i} style={{position: 'absolute', left: `${(c.from / tl.durationInFrames) * 100}%`, top: 0, width: 4, height: 10, background: C.ink}} />
      ))}
    </div>
  );
};

export const Episode: React.FC<{tl: Timeline | null}> = ({tl}) => {
  if (!tl) return <AbsoluteFill style={{background: C.bg}} />;
  const stamps = tl.scenes.flatMap((s) => s.lines.filter((l) => l.stamp).map((l) => ({at: l.from, text: l.stamp as string, color: l.stampColor ?? C.yellow})));
  return (
    <AbsoluteFill style={{background: C.bg}}>
      {tl.scenes.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.dur} name={`${s.template}-${i}`}>
          <SceneView scene={localize(s)} tl={tl} />
        </Sequence>
      ))}
      {stamps.map((st, i) => (
        <Sequence key={`st${i}`} from={st.at} durationInFrames={42} layout="none">
          <Stamp text={st.text} color={st.color} idx={i} />
        </Sequence>
      ))}
      {tl.scenes.slice(1).map((s, i) =>
        s.template === 'heading' || tl.scenes[i].template === 'title' || s.template === 'outro' ? (
          <Sequence key={`w${i}`} from={s.from - 7} durationInFrames={15} layout="none">
            <Wipe color={i % 2 ? C.sky : C.mustard} />
          </Sequence>
        ) : null,
      )}
      <Progress tl={tl} />
      {tl.audio.map((a, i) => (
        <Sequence key={`a${i}`} from={a.at} layout="none">
          <Audio src={staticFile(a.src)} volume={a.volume} />
        </Sequence>
      ))}
      {tl.sfx.map((a, i) => (
        <Sequence key={`s${i}`} from={Math.max(0, a.at)} durationInFrames={a.len ?? Infinity} layout="none">
          <Audio
            src={staticFile(a.src)}
            volume={(fr) => (a.len ? a.volume * interpolate(fr, [a.len - 10, a.len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : a.volume)}
          />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

export {currentLine};
