import React from 'react';
import {interpolate, spring, useCurrentFrame} from 'remotion';
import {C, FONT, THEMES} from '../theme';
import {VisualSpec} from '../types';
import {fadeIn, pop, revealFrame, slide, stateAt} from '../lib/anim';
import {Card, Icon, INK, RichInk, T, fmt} from './common';

type Item = {icon?: string; label?: string; sub?: string; text?: string; who?: string; value?: number; color?: string; note?: string; x?: number; y?: number; cross?: boolean};
type P = {v: VisualSpec; w: number; h: number; accent: string};

const rowLen = (t?: string) => Math.max(1, ...String(t ?? '').replace(/[{}]/g, '').split('\n').map((r) => r.length));

const items = (v: VisualSpec): Item[] =>
  ((v.items as (Item | string)[]) ?? []).map((it) => (typeof it === 'string' ? {label: it} : it));

const useKeyState = (v: VisualSpec) => {
  const f = useCurrentFrame();
  const st = stateAt(v.keys, f);
  return {f, active: st?.active ?? null, mark: st?.mark ?? null};
};

const emph = (active: number | null, i: number) => (active === null || active === undefined ? 1 : active === i ? 1.07 : 0.94);
const dim = (active: number | null, i: number) => (active === null || active === undefined || active === i ? 1 : 0.55);

// ---------- cards: アイコン付きカードを並べる ----------
const Cards: React.FC<P> = ({v, w, h, accent}) => {
  const {f, active} = useKeyState(v);
  const its = items(v);
  const n = its.length;
  const cols = n <= 3 ? n : n === 4 ? 2 : 3;
  const rows = Math.ceil(n / cols);
  const gap = 34;
  const cw = Math.min(400, (w - gap * (cols - 1)) / cols);
  const ch = Math.min(rows === 1 ? 470 : 320, (h - gap * (rows - 1)) / rows);
  const iconS = Math.min(cw * 0.62, ch * (rows === 1 ? 0.5 : 0.48));
  return (
    <div style={{display: 'flex', flexWrap: 'wrap', gap, width: cw * cols + gap * (cols - 1), justifyContent: 'center'}}>
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, n, 6);
        const s = pop(f, at);
        const on = active === i;
        return (
          <div key={i} style={{transform: `scale(${s * emph(active, i)}) rotate(${(i % 2 ? 1 : -1) * 1.2}deg)`, opacity: Math.min(1, s * 1.5) * dim(active, i)}}>
            <Card w={cw} h={ch} fill={on ? '#FFF3C9' : C.cream} border={on ? accent : INK} pad={18}>
              <Icon name={it.icon} size={iconS} />
              <T size={Math.min(50, (cw - 30) / Math.max(4, rowLen(it.label)))} style={{marginTop: 8}}>
                <RichInk text={it.label ?? ''} hi={accent} />
              </T>
              {it.sub ? (
                <T size={30} weight={700} color="#6B5E52" style={{marginTop: 4}}>
                  <RichInk text={it.sub} hi={accent} />
                </T>
              ) : null}
            </Card>
          </div>
        );
      })}
    </div>
  );
};

// ---------- flow: 矢印でつなぐ手順 ----------
const Arrow: React.FC<{p: number; color: string}> = ({p, color}) => (
  <svg width={70} height={60} viewBox="0 0 70 60" style={{opacity: p}}>
    <path d={`M6 30 H${6 + 44 * p}`} stroke={color} strokeWidth={10} strokeLinecap="round" />
    {p > 0.8 ? <path d="M40 12 L62 30 L40 48" fill="none" stroke={color} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" /> : null}
  </svg>
);

const Flow: React.FC<P> = ({v, w, accent}) => {
  const {f, active} = useKeyState(v);
  const its = items(v);
  const n = its.length;
  const cw = Math.min(340, (w - 70 * (n - 1)) / n);
  return (
    <div style={{display: 'flex', alignItems: 'center'}}>
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, n, 8);
        const s = pop(f, at);
        const on = active === i;
        return (
          <React.Fragment key={i}>
            {i > 0 ? <Arrow p={slide(f, at - 2, 8)} color={accent} /> : null}
            <div style={{transform: `scale(${s * emph(active, i)})`, opacity: Math.min(1, s * 1.5) * dim(active, i)}}>
              <Card w={cw} h={cw * 1.4} fill={on ? '#FFF3C9' : C.cream} border={on ? accent : INK} pad={14}>
                <Icon name={it.icon} size={cw * 0.78} />
                <T size={Math.min(46, (cw - 24) / Math.max(3, rowLen(it.label)))} style={{marginTop: 6}}>
                  <RichInk text={it.label ?? ''} hi={accent} />
                </T>
                {it.sub ? (
                  <T size={26} weight={700} color="#6B5E52">
                    {it.sub}
                  </T>
                ) : null}
              </Card>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

// ---------- steps: 番号付きリスト ----------
const Steps: React.FC<P> = ({v, w, h, accent}) => {
  const {f, active} = useKeyState(v);
  const its = items(v);
  const n = its.length;
  const rowH = Math.min(150, (h - 20) / n);
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: rowH * 0.14, width: Math.min(w, 1140)}}>
      {v.title ? (
        <T size={52} style={{textAlign: 'left', marginBottom: 6}}>
          <RichInk text={String(v.title)} hi={accent} />
        </T>
      ) : null}
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, n, 6);
        const s = slide(f, at, 10);
        const on = active === i;
        return (
          <div
            key={i}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 22,
              opacity: s * dim(active, i),
              transform: `translateX(${(1 - s) * -80}px) scale(${emph(active, i)})`,
              transformOrigin: '0% 50%',
              background: on ? '#FFF3C9' : C.cream,
              border: `5px solid ${on ? accent : INK}`,
              borderRadius: 24,
              padding: '10px 26px 10px 14px',
              boxShadow: `6px 8px 0 ${INK}22`,
              height: rowH * 0.86,
              boxSizing: 'border-box',
            }}
          >
            <div
              style={{
                width: rowH * 0.62,
                height: rowH * 0.62,
                borderRadius: '50%',
                background: on ? accent : INK,
                color: C.white,
                fontFamily: FONT.round,
                fontWeight: 900,
                fontSize: rowH * 0.38,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
              }}
            >
              {i + 1}
            </div>
            {it.icon ? <Icon name={it.icon} size={rowH * 0.7} /> : null}
            <T size={Math.min(62, rowH * 0.44)} style={{textAlign: 'left'}}>
              <RichInk text={it.label ?? ''} hi={accent} />
            </T>
            {it.sub ? (
              <T size={Math.min(34, rowH * 0.3)} weight={700} color="#6B5E52" style={{marginLeft: 'auto', textAlign: 'right'}}>
                <RichInk text={it.sub} hi={accent} />
              </T>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

// ---------- vs: 2つを比べる ----------
const Vs: React.FC<P> = ({v, w, h, accent}) => {
  const {f, mark} = useKeyState(v);
  const its = items(v).slice(0, 2);
  const cw = Math.min(470, (w - 160) / 2);
  const ch = Math.min(560, h - 40);
  const vsAt = revealFrame(v.keys, 1, 2, 8) + 4;
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 20, position: 'relative'}}>
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, 2, 8);
        const s = pop(f, at);
        const win = mark === (i === 0 ? 'left' : 'right');
        const lose = mark && !win && mark !== 'both';
        return (
          <React.Fragment key={i}>
            {i === 1 ? (
              <div
                style={{
                  width: 130,
                  height: 130,
                  borderRadius: '50%',
                  background: C.coral,
                  border: `6px solid ${INK}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  transform: `scale(${pop(f, vsAt, 8, 200)}) rotate(-8deg)`,
                  zIndex: 2,
                }}
              >
                <T size={58} color={C.white} style={{fontFamily: FONT.dela, fontWeight: 400}}>
                  VS
                </T>
              </div>
            ) : null}
            <div style={{transform: `scale(${s * (win ? 1.06 : lose ? 0.92 : 1)})`, opacity: Math.min(1, s * 1.5) * (lose ? 0.5 : 1), position: 'relative'}}>
              <Card w={cw} h={ch} fill={win ? '#FFF3C9' : C.cream} border={win ? accent : INK}>
                <Icon name={it.icon} size={cw * 0.55} />
                <T size={Math.min(56, (cw - 80) / Math.max(3, rowLen(it.label)))} style={{marginTop: 12, whiteSpace: 'nowrap'}}>
                  <RichInk text={it.label ?? ''} hi={accent} />
                </T>
                {it.sub ? (
                  <T size={Math.min(72, (cw - 80) / Math.max(3, rowLen(it.sub)))} weight={900} color={win ? accent : '#6B5E52'} style={{marginTop: 10}}>
                    <RichInk text={it.sub} hi={accent} />
                  </T>
                ) : null}
              </Card>
              {win ? (
                <div style={{position: 'absolute', top: -46, left: '50%', transform: `translateX(-50%) scale(${pop(f, stateAtMark(v, f))})`}}>
                  <Icon name="trophy" size={120} />
                </div>
              ) : null}
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};
const stateAtMark = (v: VisualSpec, f: number) => {
  let at = 0;
  let prev: string | null | undefined = null;
  for (const k of v.keys) {
    if (k.at > f) break;
    if (k.mark && k.mark !== prev) at = k.at;
    prev = k.mark;
  }
  return at;
};

// ---------- terminal: 黒い画面にコマンドを打つ ----------
const Terminal: React.FC<P> = ({v, w, h}) => {
  const f = useCurrentFrame();
  const lines = items(v).map((x) => x.label ?? x.text ?? '');
  const n = lines.length;
  const tw = Math.min(w, 1150);
  return (
    <div style={{width: tw, borderRadius: 22, overflow: 'hidden', border: `5px solid ${INK}`, boxShadow: `10px 12px 0 ${INK}33`, transform: `scale(${pop(f, v.from)})`}}>
      <div style={{height: 54, background: '#E9E2D6', display: 'flex', alignItems: 'center', gap: 12, padding: '0 20px', borderBottom: `4px solid ${INK}`}}>
        {['#FF6B5E', '#FFC03D', '#4FC66A'].map((c) => (
          <div key={c} style={{width: 20, height: 20, borderRadius: '50%', background: c, border: `3px solid ${INK}`}} />
        ))}
        <T size={28} weight={800} color="#5C5046" style={{marginLeft: 16}}>
          {String(v.title ?? 'ターミナル')}
        </T>
      </div>
      <div style={{background: '#1E2233', padding: '26px 34px', minHeight: Math.min(h - 120, 90 + n * 66), boxSizing: 'border-box'}}>
        {lines.map((ln, i) => {
          const at = revealFrame(v.keys, i, n, 18);
          if (f < at) return null;
          const isCmd = ln.startsWith('$ ');
          const isCmt = ln.startsWith('#');
          const body = isCmd ? ln.slice(2) : ln;
          const shown = isCmd ? Math.floor(interpolate(f - at, [0, Math.max(8, body.length * 1.2)], [0, body.length], {extrapolateRight: 'clamp'})) : body.length;
          const caret = isCmd && shown < body.length;
          return (
            <div
              key={i}
              style={{
                fontFamily: '"MPRounded", monospace',
                fontWeight: 800,
                fontSize: 50,
                lineHeight: 1.55,
                color: isCmt ? '#8E96B8' : isCmd ? '#F4F1E8' : '#9BE3A6',
                whiteSpace: 'pre',
                opacity: isCmd ? 1 : fadeIn(f, at, 6),
              }}
            >
              {isCmd ? <span style={{color: '#FFC03D'}}>$ </span> : null}
              {body.slice(0, shown)}
              {caret || (i === n - 1 && Math.floor(f / 15) % 2 === 0) ? <span style={{color: '#FFC03D'}}>▌</span> : null}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------- chat: 吹き出しのやりとり ----------
const Chat: React.FC<P> = ({v, w, accent}) => {
  const f = useCurrentFrame();
  const its = items(v);
  const n = its.length;
  const cw = Math.min(w, 1160);
  return (
    <div style={{width: cw, display: 'flex', flexDirection: 'column', gap: 28}}>
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, n, 10);
        const s = pop(f, at);
        const me = it.who === 'me';
        return (
          <div key={i} style={{display: 'flex', justifyContent: me ? 'flex-end' : 'flex-start', alignItems: 'flex-end', gap: 14, opacity: Math.min(1, s * 1.5), transform: `scale(${s})`, transformOrigin: me ? '100% 100%' : '0% 100%'}}>
            {!me ? <Icon name={it.icon ?? 'robot'} size={150} /> : null}
            <div
              style={{
                maxWidth: cw * 0.74,
                background: me ? '#D6ECFF' : C.cream,
                border: `5px solid ${INK}`,
                borderRadius: 30,
                borderBottomRightRadius: me ? 6 : 30,
                borderBottomLeftRadius: me ? 30 : 6,
                padding: '18px 28px',
                boxShadow: `6px 8px 0 ${INK}22`,
              }}
            >
              <T size={58} style={{textAlign: 'left'}}>
                <RichInk text={it.label ?? it.text ?? ''} hi={accent} />
              </T>
            </div>
            {me ? <Icon name={it.icon ?? 'laptop'} size={120} /> : null}
          </div>
        );
      })}
    </div>
  );
};

// ---------- bars: 棒グラフ ----------
const Bars: React.FC<P> = ({v, w, h, accent}) => {
  const {f, active} = useKeyState(v);
  const its = items(v);
  const n = its.length;
  const max = Number(v.max ?? Math.max(...its.map((x) => x.value ?? 0)) * 1.12);
  const chartH = h - 170;
  const bw = Math.min(170, (w - 120) / n - 40);
  const unit = String(v.unit ?? '');
  const line = v.line as {value: number; label: string} | undefined;
  const lineAt = (v.lineAt as number | undefined) ?? revealFrame(v.keys, n - 1, n, 6) + 18;
  return (
    <div style={{width: Math.min(w, 1100), height: h - 20, position: 'relative'}}>
      {v.title ? (
        <T size={46} style={{position: 'absolute', top: 0, left: 0, right: 0}}>
          <RichInk text={String(v.title)} hi={accent} />
        </T>
      ) : null}
      <div style={{position: 'absolute', left: 40, right: 40, bottom: 80, height: 6, background: INK, borderRadius: 3}} />
      <div style={{position: 'absolute', left: 60, right: 60, bottom: 86, height: chartH, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around'}}>
        {its.map((it, i) => {
          const at = revealFrame(v.keys, i, n, 6);
          const g = f < at ? 0 : spring({frame: f - at, fps: 30, config: {damping: 16, stiffness: 90}});
          const val = (it.value ?? 0) * Math.min(1, g);
          const bh = (chartH - 70) * ((it.value ?? 0) / max) * g;
          const on = active === i || it.color === 'accent';
          return (
            <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', width: bw + 40, opacity: f < at ? 0 : dim(active, i)}}>
              <T size={50} color={on ? accent : INK}>
                {fmt(val, Number(v.digits ?? 0))}
                <span style={{fontSize: 30}}>{unit}</span>
              </T>
              <div
                style={{
                  width: bw,
                  height: Math.max(0, bh),
                  marginTop: 6,
                  background: on ? accent : it.color && it.color !== 'accent' ? it.color : '#CFC6B8',
                  border: `5px solid ${INK}`,
                  borderBottom: 'none',
                  borderRadius: '16px 16px 0 0',
                  boxSizing: 'border-box',
                }}
              />
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 60, right: 60, bottom: 0, height: 74, display: 'flex', justifyContent: 'space-around', alignItems: 'flex-start'}}>
        {its.map((it, i) => (
          <T key={i} size={Math.min(36, ((bw + 60) / Math.max(3, rowLen(it.label))) * 1.05)} weight={900} style={{width: bw + 60, lineHeight: 1.1, opacity: f < revealFrame(v.keys, i, n, 6) ? 0 : 1, whiteSpace: 'nowrap'}}>
            {it.label}
          </T>
        ))}
      </div>
      {line && f >= lineAt ? (
        <div
          style={{
            position: 'absolute',
            left: 40,
            right: 40,
            bottom: 86 + (chartH - 70) * (line.value / max),
            borderTop: `5px dashed ${C.coral}`,
            opacity: fadeIn(f, lineAt, 10),
          }}
        >
          <div style={{position: 'absolute', right: 0, top: -50, background: C.coral, color: C.white, fontFamily: FONT.round, fontWeight: 900, fontSize: 30, padding: '4px 14px', borderRadius: 12}}>
            {line.label}
          </div>
        </div>
      ) : null}
    </div>
  );
};

// ---------- big: 大きな数字 ----------
const Big: React.FC<P> = ({v, accent}) => {
  const f = useCurrentFrame();
  const at = v.from;
  const value = Number(v.value ?? 0);
  const p = interpolate(f - at, [0, 24], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const eased = 1 - Math.pow(1 - p, 3);
  const s = pop(f, at, 9, 160);
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${s})`}}>
      {v.icon ? <Icon name={String(v.icon)} size={190} style={{marginBottom: -6}} /> : null}
      {v.label ? (
        <T size={50} style={{marginBottom: 4}}>
          <RichInk text={String(v.label)} hi={accent} />
        </T>
      ) : null}
      <div style={{fontFamily: FONT.dela, fontSize: Number(v.size ?? 210), color: accent, lineHeight: 1.05, WebkitTextStroke: `10px ${INK}`, paintOrder: 'stroke fill', filter: `drop-shadow(8px 10px 0 ${INK}33)`}}>
        {String(v.prefix ?? '')}
        {fmt(value * eased, Number(v.digits ?? 0))}
        <span style={{fontSize: Number(v.size ?? 210) * 0.42}}>{String(v.suffix ?? '')}</span>
      </div>
      {v.caption ? (
        <T size={44} weight={800} color="#5C5046" style={{marginTop: 12, opacity: fadeIn(f, at + 16, 10)}}>
          <RichInk text={String(v.caption)} hi={accent} />
        </T>
      ) : null}
    </div>
  );
};

// ---------- quote / title: ひとことカード ----------
const Quote: React.FC<P> = ({v, w, accent}) => {
  const f = useCurrentFrame();
  const s = pop(f, v.from, 10, 170);
  const text = String(v.text ?? '');
  const longest = Math.max(...text.split('\n').map((r) => r.replace(/[{}]/g, '').length));
  const fs = Math.min(116, (Math.min(w, 1100) - 130) / Math.max(4, longest));
  const cw = Math.min(w, 1100, Math.max(640, longest * fs + 140));
  return (
    <div style={{transform: `scale(${s}) rotate(-1.5deg)`, position: 'relative'}}>
      <Card w={cw} pad={46} fill={C.cream}>
        {v.icon ? <Icon name={String(v.icon)} size={200} style={{marginBottom: 6}} /> : null}
        <T size={fs}>
          <RichInk text={text} hi={accent} />
        </T>
        {v.sub ? (
          <T size={42} weight={800} color="#6B5E52" style={{marginTop: 14}}>
            <RichInk text={String(v.sub)} hi={accent} />
          </T>
        ) : null}
      </Card>
      <div style={{position: 'absolute', top: -24, left: cw / 2 - 90, width: 180, height: 48, background: `${accent}AA`, transform: 'rotate(-4deg)', borderRadius: 6}} />
    </div>
  );
};

// ---------- check: チェックリスト ----------
const Check: React.FC<P> = ({v, w, h, accent}) => {
  const {f, active} = useKeyState(v);
  const its = items(v);
  const n = its.length;
  const rowH = Math.min(112, (h - 60) / n);
  return (
    <Card w={Math.min(w, 1040)} pad={34} style={{alignItems: 'stretch', transform: `scale(${pop(f, v.from)})`}}>
      {v.title ? (
        <T size={50} style={{marginBottom: 14}}>
          <RichInk text={String(v.title)} hi={accent} />
        </T>
      ) : null}
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, n, 8);
        const p = pop(f, at, 10, 200);
        const on = active === i;
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, height: rowH, opacity: f < at ? 0.25 : dim(active, i)}}>
            <div style={{width: rowH * 0.62, height: rowH * 0.62, border: `5px solid ${INK}`, borderRadius: 12, background: C.white, position: 'relative', flexShrink: 0}}>
              <svg viewBox="0 0 40 40" style={{position: 'absolute', inset: -10, width: rowH * 0.62 + 20, height: rowH * 0.62 + 20, transform: `scale(${p})`}}>
                {it.cross ? (
                  <path d="M10 10 L30 30 M30 10 L10 30" stroke={C.coral} strokeWidth={6} strokeLinecap="round" />
                ) : (
                  <path d="M8 21 L17 30 L33 9" fill="none" stroke={C.leaf} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
                )}
              </svg>
            </div>
            <T size={Math.min(50, rowH * 0.44)} style={{textAlign: 'left', transform: `scale(${on ? 1.05 : 1})`, transformOrigin: '0 50%'}}>
              <RichInk text={it.label ?? ''} hi={accent} />
            </T>
          </div>
        );
      })}
    </Card>
  );
};

// ---------- meter: 横ゲージ（%） ----------
const Meter: React.FC<P> = ({v, w, accent}) => {
  const f = useCurrentFrame();
  const its = items(v);
  const mw = Math.min(w, 1000);
  const th = v.threshold as {value: number; label: string} | undefined;
  return (
    <div style={{width: mw, display: 'flex', flexDirection: 'column', gap: 34}}>
      {v.title ? (
        <T size={50}>
          <RichInk text={String(v.title)} hi={accent} />
        </T>
      ) : null}
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, its.length, 10);
        const g = f < at ? 0 : spring({frame: f - at, fps: 30, config: {damping: 18, stiffness: 70}});
        const val = (it.value ?? 0) * g;
        const col = it.color === 'accent' ? accent : it.color ?? '#CFC6B8';
        return (
          <div key={i} style={{opacity: f < at ? 0 : 1}}>
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
              <T size={40} weight={800} style={{textAlign: 'left'}}>
                <RichInk text={it.label ?? ''} hi={accent} />
              </T>
              <T size={52} color={it.color === 'accent' ? accent : INK}>
                {it.note && g > 0.95 ? it.note : `${fmt(val)}%`}
              </T>
            </div>
            <div style={{height: 54, border: `5px solid ${INK}`, borderRadius: 30, background: C.white, position: 'relative', overflow: 'visible', marginTop: 6}}>
              <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${Math.min(100, val)}%`, background: col, borderRadius: 26}} />
              {th ? <div style={{position: 'absolute', left: `${th.value}%`, top: -14, bottom: -14, borderLeft: `5px dashed ${C.coral}`}} /> : null}
            </div>
          </div>
        );
      })}
      {th ? (
        <T size={34} weight={800} color={C.coral} style={{textAlign: 'left', marginLeft: `${Math.max(0, th.value - 12)}%`}}>
          ▲ {th.label}
        </T>
      ) : null}
    </div>
  );
};

// ---------- scatter: 散布図 ----------
const Scatter: React.FC<P> = ({v, w, h, accent}) => {
  const {f, mark} = useKeyState(v);
  const its = items(v);
  const n = its.length;
  const W = Math.min(w, 1040);
  const H = Math.min(h - 40, 640);
  const [x0, x1] = (v.xRange as number[]) ?? [0, 10];
  const [y0, y1] = (v.yRange as number[]) ?? [0, 100];
  const px = (x: number) => 110 + ((x - x0) / (x1 - x0)) * (W - 150);
  const py = (y: number) => H - 90 - ((y - y0) / (y1 - y0)) * (H - 130);
  return (
    <div style={{width: W, height: H, position: 'relative', transform: `scale(${pop(f, v.from, 14, 150)})`}}>
      <Card w={W} h={H} pad={0} style={{position: 'absolute', inset: 0}} />
      <div style={{position: 'absolute', left: 104, top: 30, bottom: 84, borderLeft: `5px solid ${INK}`}} />
      <div style={{position: 'absolute', left: 104, right: 30, bottom: 84, borderTop: `5px solid ${INK}`}} />
      <T size={32} weight={800} style={{position: 'absolute', bottom: 24, left: 110, right: 30}}>
        {String(v.xLabel ?? '')}
      </T>
      <T size={32} weight={800} style={{position: 'absolute', left: -6, top: H / 2 - 30, width: 100, transform: 'rotate(-90deg)', transformOrigin: '50% 50%', whiteSpace: 'nowrap'}}>
        {String(v.yLabel ?? '')}
      </T>
      {its.map((it, i) => {
        const at = revealFrame(v.keys, i, n, 3);
        const s = pop(f, at, 9, 220);
        const hl = it.color === 'accent';
        return (
          <div key={i} style={{position: 'absolute', left: px(it.x ?? 0) - 17, top: py(it.y ?? 0) - 17, width: 34, height: 34, borderRadius: '50%', background: hl ? accent : '#9FB7D9', border: `4px solid ${INK}`, transform: `scale(${s * (hl ? 1.5 : 1)})`, zIndex: hl ? 2 : 1}}>
            {hl && it.label ? (
              <div style={{position: 'absolute', left: 40, top: -46, whiteSpace: 'nowrap', background: accent, color: C.white, fontFamily: FONT.round, fontWeight: 900, fontSize: 24, padding: '2px 12px', borderRadius: 10, border: `3px solid ${INK}`}}>
                {it.label}
              </div>
            ) : null}
          </div>
        );
      })}
      {mark ? (
        <div style={{position: 'absolute', right: 40, top: 40, transform: `scale(${pop(f, stateAtMark(v, f))}) rotate(6deg)`, background: C.coral, color: C.white, fontFamily: FONT.round, fontWeight: 900, fontSize: 46, padding: '8px 24px', borderRadius: 16, border: `5px solid ${INK}`}}>
          {mark}
        </div>
      ) : null}
    </div>
  );
};

// ---------- image: イラストを大きく ----------
const ImageV: React.FC<P> = ({v, w, h, accent}) => {
  const f = useCurrentFrame();
  const s = pop(f, v.from, 12, 150);
  const iw = Math.min(w, Number(v.w ?? 980));
  const zoom = interpolate(f - v.from, [0, 300], [1, 1.06], {extrapolateRight: 'clamp'});
  return (
    <div style={{transform: `scale(${s}) rotate(${Number(v.rot ?? -1.5)}deg)`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={{width: iw, height: Math.min(h - 100, iw * 0.5625), border: `6px solid ${INK}`, borderRadius: 24, overflow: 'hidden', background: C.white, boxShadow: `10px 12px 0 ${INK}33`}}>
        <Icon name={String(v.src)} size={iw} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})`}} />
      </div>
      {v.caption ? (
        <T size={44} style={{marginTop: 18}}>
          <RichInk text={String(v.caption)} hi={accent} />
        </T>
      ) : null}
    </div>
  );
};

const REG: Record<string, React.FC<P>> = {
  cards: Cards,
  flow: Flow,
  steps: Steps,
  vs: Vs,
  terminal: Terminal,
  chat: Chat,
  bars: Bars,
  big: Big,
  quote: Quote,
  title: Quote,
  check: Check,
  meter: Meter,
  scatter: Scatter,
  image: ImageV,
};

export const Visual: React.FC<{v: VisualSpec; w: number; h: number; theme?: string | null}> = ({v, w, h, theme}) => {
  const f = useCurrentFrame();
  const Comp = REG[v.type];
  if (!Comp) return null;
  const accent = (v.accent as string) ?? (THEMES[theme ?? 'mustard'] ?? THEMES.mustard).tag;
  // 次の図に替わる直前にすっと消える
  const out = interpolate(f, [v.to - 6, v.to], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const floatY = Math.sin((f - v.from) / 28) * 5;
  return (
    <div style={{width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: out, transform: `translateY(${floatY}px) scale(${0.96 + out * 0.04})`}}>
      <Comp v={v} w={w} h={h} accent={accent} />
    </div>
  );
};
