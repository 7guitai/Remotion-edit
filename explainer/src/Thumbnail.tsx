import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT, outlined} from './theme';
import {ensureFonts} from './fonts';
import {Pattern} from './scenes/Intro';
import {Rich} from './components/Subtitle';
import {Icon} from './visuals/common';

ensureFonts();

export type ThumbProps = {
  lines: string[]; // {語} で黄色
  badge?: string;
  pose?: string;
  character?: string;
  color?: string;
  icon?: string | null;
  pattern?: string;
};

// 1280x720 サムネイル：極太2〜3行＋大きなキャラ＋集中線
export const Thumbnail: React.FC<ThumbProps> = ({lines, badge, pose = 'surprise', character = 'konoha', color = '#FF7F6E', icon, pattern = 'zoom'}) => {
  const longest = Math.max(...lines.map((r) => r.replace(/[{}]/g, '').length));
  const fs = Math.min(150, Math.floor(860 / Math.max(3, longest)));
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div style={{position: 'absolute', inset: 0, transform: 'scale(0.6667)', transformOrigin: '0 0', width: 1920, height: 1080}}>
        <Pattern pattern={pattern} color={color} local={0} />
      </div>
      {icon ? <Icon name={icon} size={250} style={{position: 'absolute', right: 380, top: 30, transform: 'rotate(10deg)'}} /> : null}
      <Img src={staticFile(`chars/${character}/${pose}.png`)} style={{position: 'absolute', right: -60, bottom: -40, width: 640, height: 640, objectFit: 'contain', filter: 'drop-shadow(0 0 0 #fff) drop-shadow(6px 0 0 #fff) drop-shadow(-6px 0 0 #fff) drop-shadow(0 6px 0 #fff) drop-shadow(0 -6px 0 #fff)'}} />
      <div style={{position: 'absolute', left: 40, top: badge ? 120 : 80, width: 900}}>
        {lines.map((r, i) => (
          <div key={i} style={{fontFamily: FONT.round, fontWeight: 900, fontSize: fs, lineHeight: 1.12, color: C.white, ...outlined(C.navy, Math.round(fs * 0.2)), filter: 'drop-shadow(0 8px 0 rgba(34,48,92,0.45))', whiteSpace: 'nowrap', transform: `rotate(${i % 2 ? 1.5 : -2}deg)`}}>
            <Rich text={r} />
          </div>
        ))}
      </div>
      {badge ? (
        <div style={{position: 'absolute', left: 40, top: 34, background: C.navy, color: C.yellow, fontFamily: FONT.round, fontWeight: 900, fontSize: 52, padding: '6px 26px', borderRadius: 16, transform: 'rotate(-2deg)', border: `5px solid ${C.white}`}}>
          {badge}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
