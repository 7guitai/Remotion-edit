// 進行と合成。draw(t) は t 秒の絵を1枚描く（同じ t なら必ず同じ絵）
const Q = TL.cues, BT = TL.beat, V = Q.verse[0], O = Q.outro[0], CT = Q.count[0], PK = Q.peek[0], JP = Q.jump[0], BY = Q.bye[0], bar = (s, b) => s + b * 4 * BT;
const inSong = t => Math.max(win(t, V - .1, PK, .3, .25), win(t, O - .2, bar(O, 4), .3, .6));
const K = {
  lean: track([[0, .8], [Q.hear[0] - .1, 1.02, .3], [Q.hear[1], .3, .4, 'b'], [CT - .1, 0, .35], [V - .15, .05, .3, 'b'], [bar(V, 2) - .1, .62, .3, 'b'], [bar(V, 3) - .1, .1, .35, 'b'], [bar(V, 4) - .1, -.08, .4], [bar(V, 6) - .1, .3, .3, 'b'], [bar(V, 7), .8, .3, 'b'], [PK, -.05, .35], [Q.moh[0], .15, .3], [O - .2, -.12, .3], [bar(O, 1) - .1, .38, .25, 'b'], [bar(O, 2) - .1, -.12, .3, 'b'], [bar(O, 3) - .1, .3, .3, 'b'], [BY - .2, .5, .5]]),
  yaw: track([[0, -.12], [.9, .12, .5], [Q.hear[0], -.05, .25], [Q.intro[0], .22, .3], [Q.intro[0] + .9, 0, .3], [Q.nya1[0], .3, .25], [CT - .15, 0, .25], [bar(V, 1), -.18, .5], [bar(V, 2), .1, .4], [bar(V, 3), -.4, .3], [bar(V, 3) + 2 * BT, .4, .35], [bar(V, 4), .2, .4], [bar(V, 5), -.22, .5], [bar(V, 6), 0, .3], [PK + .3, .1, .2], [JP, 0, .3], [Q.moh[0], .1, .3], [O, 0, .3], [bar(O, 1), .12, .3], [bar(O, 2), -.1, .3], [bar(O, 3), 0, .3]]),
  pitch: track([[0, .05], [Q.hear[0], -.1, .3], [Q.intro[0], .12, .3], [Q.nya1[0], .34, .25], [CT - .1, 0, .25], [bar(V, 4), -.28, .4], [bar(V, 5) + BT, -.05, .5], [bar(V, 6), .1, .2], [bar(V, 7), -.05, .3], [PK + .2, .12, .2], [JP + .1, -.3, .3], [JP + .62, .2, .1], [Q.moh[0], -.18, .35], [O - .1, 0, .3], [BY, .02, .3]]),
  roll: track([[0, -.05], [Q.hear[0], .13, .3], [Q.intro[0], -.05, .3], [Q.nya1[0], .1, .3], [CT, 0, .3], [bar(V, 5), .1, .4], [bar(V, 6), 0, .3], [bar(V, 7), .09, .3], [PK, 0, .2], [BY, .1, .4]]),
  blush: track([[0, .35], [bar(V, 5), .85, .5], [bar(V, 6), .5, .5], [bar(V, 7), .8, .4], [Q.block[0], .7, .2], [JP, .45, .3], [O, .6, .3], [BY, 1, .5]]),
  smile: track([[0, .3], [Q.intro[0], .9, .2], [CT, 1, .2], [bar(V, 2), .4, .3], [bar(V, 4), .9, .3], [PK + .2, -.3, .15], [Q.moh[0], .2, .2], [O - .4, 1, .2]]),
  joy: track([[0, 0], [bar(V, 5) + BT * .5, 1, .1], [bar(V, 5) + BT * 3, 0, .1], [bar(V, 7) + BT, 1, .1], [PK, 0, .05], [bar(O, 3) + BT * 2, 1, .1], [BY + .85, 0, .1], [Q.bye[1] + .05, 1, .1]]),
  open: track([[0, 1], [bar(V, 2), .72, .2], [bar(V, 3), 1, .15], [PK + .15, 1.12, .08], [Q.moh[0], .5, .15], [Q.moh[0] + .9, 1, .15]]),
  zoom: track([[0, 1.24], [Q.hear[1], 1.12, .4], [CT - .15, 1, .3], [bar(V, 2) - .1, 1.1, .25], [bar(V, 3) - .1, 1, .35], [bar(V, 5) - .1, 1.12, 1.2], [bar(V, 6) - .1, 1, .25], [bar(V, 7), 1.14, .3], [PK, 1, .3], [Q.moh[0], 1.1, .6], [O - .2, 1, .3], [bar(O, 1) - .1, 1.08, .25], [bar(O, 2) - .1, 1, .25], [BY - .2, 1.17, .6]]),
  // マイク: 0=歌う位置 1=画面へ突き出す 2=口元から離して持つ
  thrust: track([[0, 0], [CT - .2, 1, .28, 'b'], [V - .42, 0, .34], [bar(O, 1) + 2.4 * BT, .62, .25, 'b'], [bar(O, 2) - .15, 0, .25]]),
  away: track([[0, 0], [Q.hear[1] - .05, 1, .35], [CT - .2, 0, .2], [PK + .1, 1, .2], [O - .35, 0, .3], [bar(O, 4), 1, .4], [BY + 1.6, .2, .4]]),
};
// 左手（画面の右側）: [時刻, [x, y, 角度, 親人中薬小]]
const REST = [835, 1240, 2.3, .8, .8, .8, .8, .8], PAW = [868, 830, .12, .5, .3, .3, .3, .3], OPEN = [905, 900, .5, 1, 1, 1, 1, 1];
const LH = [[0, REST], [Q.hear[0] - .1, [884, 640, -.25, 1, 1, 1, 1, 1], .3], [Q.intro[0], [900, 1120, 1.5, .9, 1, .8, .8, .8], .3], [CT - .12, [862, 860, .1, .2, 1, .1, .1, .1], .25], [CT + 2 * BT - .1, [862, 850, .1, .2, 1, 1, .1, .1], .12], [V - .3, REST, .4],
  [bar(V, 1), OPEN, .4], [bar(V, 2) - .1, [900, 905, .05, .2, 1, .1, .1, .1], .3], [bar(V, 3), REST, .4], [bar(V, 4) - .1, [910, 640, .35, 1, 1, 1, 1, 1], .5], [bar(V, 5), [850, 900, -.15, .9, 1, 1, 1, 1], .4], [bar(V, 6) - .1, PAW, .25], [bar(V, 7), OPEN, .3],
  [PK + .3, [850, 900, .3, 1, 1, 1, 1, 1], .2], [JP, REST, .3], [Q.moh[0] + .7, [885, 860, .3, 1, 1, 1, 1, 1], .3], [O - .1, PAW, .25], [bar(O, 1) - .1, [872, 830, .1, .2, 1, .1, .1, .1], .25], [bar(O, 2) - .1, PAW, .25], [bar(O, 3) - .1, OPEN, .3], [BY + .6, [880, 840, .15, 1, 1, 1, 1, 1], .4]];
const lhAt = t => { let v = LH[0][1]; for (const [a, b, d] of LH.slice(1)) { if (t <= a) break; const u = ss((t - a) / d); v = v.map((x, i) => lerp(x, b[i], u)); } return v; };
const VW = { a: [48, 46], i: [48, 20], u: [22, 21], e: [46, 30], o: [30, 39], N: [22, 0], A: [40, 36], I: [40, 14], U: [18, 14], E: [40, 24], O: [28, 30] };
function lips(t) { let w = 0, a = 0, b = 0; for (const [s, e, v] of TL.mouth) { if (s > t + .08 || e < t - .08) continue; const k = win(t, s, e - .03, .06, .07), q = VW[v] || VW.N; w += k; a += q[0] * k; b += q[1] * k; } return w > .02 ? [a / w, b / Math.max(1, w)] : [22, 0]; }
const blink = (t, seed = 0) => { let m = 0; for (let i = 0, x = 1.4 + seed; i < 24; i++, x += 1.7 + rnd(i + seed * 9) * 2.6) { const d = Math.abs(t - x); if (d < .1) m = Math.max(m, 1 - d / .1); } return ss(m * 1.3); };

const elbow = (a, b, l, k) => { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, h = Math.sqrt(Math.max(0, l * l - d * d / 4)), s = (-dy * k + dx * .5 > dy * k - dx * .5) ? 1 : -1; return [(a[0] + b[0]) / 2 - dy / d * h * s, (a[1] + b[1]) / 2 + dx / d * h * s]; };   // 肘は外側の下へ
function base(t) {                                // 揺れ物を除いた姿勢
  const sg = inSong(t), org = t > O - .5 ? O : V, ph = (t - org) / BT, dip = sg * (.5 - .5 * Math.cos(2 * PI * (ph - .5))) ** .8, sway = sg * Math.sin(PI * (ph + .5)) * (t > O - .5 ? 1.15 : 1), L = K.lean(t);
  const idle = Math.sin(t * 2.1) * .5, cnt = win(t, CT, V, .1) * Math.abs(Math.sin(PI * (t - CT) / BT)), hit = Math.exp(-Math.max(0, t - JP - .6) * 9) * (t > JP + .6 ? 1 : 0), d = dip + cnt * .5 + hit * 2.2 + (t > PK + .2 && t < PK + .5 ? -Math.sin((t - PK - .2) / .3 * PI) * 1.6 : 0);
  const pan = t > Q.block[0] && t < JP ? Math.sin((t - Q.block[0]) * 5.2) * win(t, Q.block[0], JP - .1, .3) : 0;     // 猫をよけてのぞこうとする
  const paw = win(t, bar(V, 6), bar(V, 7), .2) + win(t, O, bar(O, 1) - BT, .2) + win(t, bar(O, 2), bar(O, 3) - BT, .2);
  return { L, dip: d, sg, paw, hx: 548 + sway * 30 + L * 6 + wob(t, 1) * 7 + pan * 95, hy: 600 + d * 27 + L * 105 + idle * 4, hs: 1.66 * (1 + .4 * L), yaw: K.yaw(t) + wob(t, 3) * .05 + sway * .06, pitch: K.pitch(t) + wob(t, 5) * .035 + dip * .05, roll: K.roll(t) + sway * .06 + wob(t, 8) * .018 - pan * .13 + paw * sway * .06, sway, pan };
}
// 髪・スカートの揺れをばねで先に計算
const SIM = (() => { const F = 120, n = Math.ceil(TL.dur * F) + 2, A = { hair: [], skirt: [] }; let hp = null, hv = 0, sp = 0, sv = 0; for (let i = 0; i < n; i++) { const t = i / F, b = base(t), x = b.hx + b.roll * 170; if (hp === null) hp = x; hv += ((x - hp) * 95 - hv * 7) / F; hp += hv / F; const g = b.sway * 26 + b.pan * 30; sv += ((g - sp) * 80 - sv * 6) / F; sp += sv / F; A.hair.push((hp - x) * .75 + wob(t * 1.3, 2) * 9 - 5); A.skirt.push(sp + wob(t, 4) * 6); } return (k, t) => A[k][clamp(Math.round(t * F), 0, n - 1)]; })();

const LB = canvas(), LF = canvas(), LG = canvas(), BG = makeBG(), OUTC = document.getElementById('c').getContext('2d');
function draw(t) {
  t = clamp(t, 0, TL.dur); const b = base(t), L = b.L, [mw, mh] = lips(t), th = K.thrust(t), aw = K.away(t), sil = mh < 2 ? K.smile(t) : K.smile(t) * .6;
  const P = { ...b, cs: 1 + L * .16, chest: [544 + b.sway * 14 + b.pan * 34, 972 + b.dip * 20 + L * 66], hip: [540 + b.sway * 20 + b.pan * 10, 1372 + b.dip * 15 + L * 20], sw: SIM('hair', t), skirt: SIM('skirt', t), stepL: b.sg * Math.max(0, b.sway) * 16, stepR: b.sg * Math.max(0, -b.sway) * 16,
    open: K.open(t) * (1 - blink(t)), joy: K.joy(t), wink: win(t, bar(O, 1) + BT * 2.6, bar(O, 2) - .1, .08), look: [clamp(-b.yaw * .9 + wob(t * .7, 9) * .15, -1, 1), clamp(-b.pitch * .7, -1, 1)], shock: win(t, PK + .15, Q.block[1], .1, .3), blush: K.blush(t), mw: mw * (1 + .1 * (K.smile(t) - .5)), mh: mh * (1 + .12 * L), sm: sil, earf: Math.sin(t * 3) };
  if (t > Q.nya1[0] - .1 && t < CT - .1) P.look = [.7, .9]; if (t > JP && t < Q.moh[0] + .9) P.look = [0, -.95]; if (t > PK + .2 && t < JP) P.look = [-b.pan * .5, .75];
  const Z = K.zoom(t), zoomIn = c => { c.translate(548, 650); c.scale(Z, Z); c.translate(-548, -650); };
  // --- 背景 ---
  const c = LB; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H);
  const zb = 1 + L * .05 + .012 * Math.sin(t * .5), blur = clamp(1.2 + L * 4 + th * 5, 0, 8); c.save(); c.filter = `blur(${blur.toFixed(2)}px)`; zoomIn(c); c.translate(540 - b.sway * 4 + wob(t * .6, 1) * 6, 1650 + wob(t * .5, 2) * 5); c.scale(zb, zb); c.translate(-540, -1650); c.drawImage(BG, -BGM, -BGM); c.filter = 'none'; c.restore();
  // 花びら（人物の後ろ）
  for (let i = 0; i < 9; i++) { const T = 7 + rnd(i) * 5, u = ((t / T + rnd(i + 30)) % 1 + 1) % 1, s = i < 3 ? 1.9 : 1.1, x = lerp(1180, -120, u) + Math.sin(u * 9 + i) * 50, y = rnd(i + 70) * 1100 + u * 900 - 200; c.save(); if (i < 3) c.filter = 'blur(3px)'; c.translate(x, y); c.rotate(u * 9 + i); c.scale(s, s * (.45 + .55 * Math.abs(Math.cos(u * 14 + i)))); shape(c, [[0, -13, 1], [11, -4], [8, 11], [0, 15, 1], [-8, 11], [-11, -4]], i % 2 ? '#ffc9c0' : '#ffe1d8', 1.2, null, '#e59aa0'); c.restore(); }
  // --- 人物 ---
  const f = LF; f.setTransform(1, 0, 0, 1, 0, 0); f.clearRect(0, 0, W, H); f.save(); zoomIn(f);
  f.save(); shape(f, [[470, 1800], [640, 1815], [650, 1740], [470, 1640], [250, 1500], [70, 1440], [-60, 1470], [-60, 1590], [120, 1640], [320, 1720]], '#a5c3ee', 0); f.restore();
  // 足元の猫
  const cl = ss((t - (PK - .75)) / .45); if (cl < 1) { const nod = b.sg * Math.sin(PI * (t - V) / BT); const m = win(t, Q.nya1[0] + .05, Q.nya1[1] - .12, .08); catSit(f, 806 + cl * 130, 1585 + cl * 420 - Math.sin(cl * PI) * 70, .98, t, { blink: blink(t, .8), look: [t > CT ? -.5 : -.6, -.7], ear: Math.max(0, Math.sin(t * 1.7)) ** 12, mouth: m, tilt: -.06 + nod * .09 }); }
  backHair(f, P); legs(f, P); torso(f, P, t);
  const lh = lhAt(t), pawB = b.paw * Math.sin(2 * PI * (t - O) / BT) * 24, wave = win(t, BY + .9, TL.dur, .3) * Math.sin(t * 11), hp = [lh[0] + b.sway * 16 + wave * 16 + L * 26, lh[1] + b.dip * 12 + pawB + L * 24], hr = lh[2] + wave * .28 + b.paw * b.sway * .16;
  const shR = [P.chest[0] + 176 * P.cs, P.chest[1] - 20], dirn = [Math.sin(hr), -Math.cos(hr)], wr = [hp[0] - dirn[0] * 48, hp[1] - dirn[1] * 48], el = elbow(shR, wr, 172 * P.cs, 1);
  const slL = () => sleeve(f, shR, el, wr, 74 * P.cs, 58, false);
  const drawL = () => { hand(f, hp[0], hp[1], 1.12 * (1 + L * .12), hr, lh.slice(3), 1); f.save(); f.beginPath(); f.arc(wr[0], wr[1], 62, 0, 7); f.clip(); slL(); f.restore(); };   // 手と袖口だけ髪より前
  // マイクと右手
  const R0 = rot(P)(0, 133, 130), mo = [P.hx + (R0[0] * Math.cos(P.roll) - R0[1] * Math.sin(P.roll)) * P.hs, P.hy + (R0[0] * Math.sin(P.roll) + R0[1] * Math.cos(P.roll)) * P.hs];
  const mm = [[mo[0] - 74 - L * 14, mo[1] + 112 + L * 26, .52, 1.32 * (1 + L * .16), 1], [390, 1010, .5, 4.3, .42], [286 + b.sway * 10, 1010 + b.dip * 10 + L * 20, -.12, 1.32 + L * .1, 1]], mix = i => lerp(lerp(mm[0][i], mm[2][i], aw), mm[1][i], th), M = { x: mix(0), y: mix(1), a: mix(2), s: mix(3), sh: mix(4), hz: lerp(1, .62, th), gy: lerp(120, 92, th) };
  const gp = [M.x - Math.sin(M.a) * M.gy * M.s - Math.cos(M.a) * 44 * M.s * M.hz, M.y + Math.cos(M.a) * M.gy * M.s - Math.sin(M.a) * 44 * M.s * M.hz], shL = [P.chest[0] - 176 * P.cs, P.chest[1] - 20], wL = [gp[0] - 24 * M.s * M.hz, gp[1] + 26 * M.s * M.hz], e0 = elbow(shL, wL, 172 * P.cs, -1), eL = [lerp(e0[0], 150, clamp(th)), lerp(e0[1], 1260, clamp(th))];
  const slR = d => sleeve(d, shL, eL, wL, 74 * P.cs, lerp(58, 124, th), true), drawR = d => { mic(d, M); fist(d, M); micBall(d, M); }, near = th >= .04;
  slL(); if (!near) slR(f); headFront(f, P, t); drawL(); if (!near) drawR(f);
  // 頭の上の猫
  const hw = (x, y) => [P.hx + (x * Math.cos(P.roll) - y * Math.sin(P.roll)) * P.hs, P.hy + (x * Math.sin(P.roll) + y * Math.cos(P.roll)) * P.hs], R1 = rot(P), top = hw(...R1(4, -196, 30)), no = [Q.no0, Q.no2, Q.nya3].reduce((m, q) => Math.max(m, win(t, q[0], q[1] - .1, .06)), 0);
  if (t > JP + .1) { const u = clamp((t - JP - .1) / .5), v = ss(u), sq = u >= 1 ? Math.exp(-(t - JP - .6) * 8) * Math.cos((t - JP - .6) * 22) : -.7 * Math.sin(u * PI); catLoaf(f, lerp(860, top[0], v), lerp(2150, top[1], v) - Math.sin(u * PI) * 420 * (1 - v * .4), lerp(2.6, 1.12 * P.hs / 1.66, v), t, { tilt: P.roll * 1.1 + (1 - v) * .6 - b.sway * .04, squash: sq + b.sg * b.dip * .16, blink: blink(t, .8), happy: win(t, bar(O, 3) + BT * 2, BY + .6, .1), look: [Math.sin(t * .9) * .4, .35], ear: Math.max(0, Math.sin(t * 1.9)) ** 10, mouth: no }); }
  f.restore();
  // --- 手前 ---
  const g = LG; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); const pk = back((t - PK - .12) / .34) * (1 - ss((t - JP + .12) / .22)) * (t > PK + .12 ? 1 : 0);
  if (pk > .001) catPeek(g, 560 + b.pan * 70 + Math.sin(t * 1.4) * 12, lerp(2350, 1290, pk), 3.0, t, { tilt: b.pan * .07, blink: blink(t, .3) * .9, look: [b.pan * .4, -.05], ear: Math.max(0, Math.sin(t * 3.1)) ** 8, mouth: win(t, Q.nya2[0] + .06, Q.nya2[1] - .2, .1) });
  if (near) { g.save(); zoomIn(g); slR(g); drawR(g); g.restore(); }
  // --- 合成 ---
  const o = OUTC, dof = clamp(th * 5 + (pk > .5 ? 2.2 * pk : 0), 0, 7); o.setTransform(1, 0, 0, 1, 0, 0); o.globalCompositeOperation = 'source-over'; o.filter = 'none'; o.drawImage(LB.canvas, 0, 0);
  o.filter = dof > .1 ? `blur(${dof.toFixed(2)}px)` : 'none'; o.drawImage(LF.canvas, 0, 0); o.filter = 'none'; o.drawImage(LG.canvas, 0, 0);
  let gr = o.createLinearGradient(1080, 0, 200, 1300); gr.addColorStop(0, 'rgba(255,214,190,.34)'); gr.addColorStop(.5, 'rgba(255,240,240,.08)'); gr.addColorStop(1, 'rgba(120,160,240,0)'); o.globalCompositeOperation = 'screen'; o.fillStyle = gr; o.fillRect(0, 0, W, H);
  o.globalCompositeOperation = 'multiply'; gr = o.createLinearGradient(0, 1920, 500, 900); gr.addColorStop(0, '#cfdcfb'); gr.addColorStop(1, '#ffffff'); o.fillStyle = gr; o.fillRect(0, 0, W, H); o.globalCompositeOperation = 'source-over';
}
window.draw = draw; draw(0);
