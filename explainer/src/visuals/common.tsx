import React from 'react';
import {Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {SVG_ICONS} from './svgIcons';
import PNG_ICONS from '../pngIcons.json';

export const INK = '#3A3029';

// 手描き風の白カード（キャラの線画と合わせて濃い茶の線）
export const Card: React.FC<{
  w?: number | string;
  h?: number | string;
  pad?: number;
  fill?: string;
  border?: string;
  radius?: number;
  style?: React.CSSProperties;
  children?: React.ReactNode;
}> = ({w, h, pad = 24, fill = C.cream, border = INK, radius = 28, style, children}) => (
  <div
    style={{
      width: w,
      height: h,
      padding: pad,
      background: fill,
      border: `5px solid ${border}`,
      borderRadius: radius,
      boxShadow: `8px 10px 0 ${border}22`,
      boxSizing: 'border-box',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      ...style,
    }}
  >
    {children}
  </div>
);

export const Icon: React.FC<{name?: string | null; size: number; style?: React.CSSProperties}> = ({name, size, style}) => {
  if (!name) return null;
  if (!name.includes('/') && !(PNG_ICONS as string[]).includes(name) && SVG_ICONS[name]) {
    return (
      <svg viewBox="0 0 200 200" width={size} height={size} style={{overflow: 'visible', filter: 'drop-shadow(0 6px 0 rgba(58,48,41,0.12))', ...style}}>
        {SVG_ICONS[name]}
      </svg>
    );
  }
  const src = name.includes('/') ? staticFile(name) : staticFile(`icons/${name}.png`);
  return <Img src={src} style={{width: size, height: size, objectFit: 'contain', ...style}} />;
};

export const T: React.FC<{size: number; color?: string; weight?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({
  size,
  color = INK,
  weight = 900,
  style,
  children,
}) => (
  <div style={{fontFamily: FONT.round, fontWeight: weight, fontSize: size, color, lineHeight: 1.2, textAlign: 'center', ...style}}>
    {children}
  </div>
);

// テキスト中の {語} を色付けする（図の中用）
export const RichInk: React.FC<{text: string; hi: string}> = ({text, hi}) => {
  const parts = String(text).split(/(\{[^}]+\}|\n)/g).filter((p) => p !== '');
  return (
    <>
      {parts.map((p, i) =>
        p === '\n' ? (
          <br key={i} />
        ) : p.startsWith('{') ? (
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

export const fmt = (n: number, digits = 0) =>
  n.toLocaleString('ja-JP', {minimumFractionDigits: digits, maximumFractionDigits: digits});
