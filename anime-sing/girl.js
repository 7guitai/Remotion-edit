// 女の子。頭は「奥行きを持つ点」を回して描く。体は俯瞰の遠近（頭が大きく足が小さい）で描く
const SK = '#fbeeec', SK2 = '#dccbdd', H1 = '#5a5a82', H2 = '#1d2749', H3 = '#7d7ba4', MINT = '#6fdccb', CO = '#ff8562', CO2 = '#b9587a', CREAM = '#fff7ee', CREAM2 = '#bccbf0';
const headXf = (c, P) => { c.translate(P.hx, P.hy); c.rotate(P.roll); c.scale(P.hs, P.hs); };
const rot = P => { const a = Math.cos(P.yaw), b = Math.sin(P.yaw), d = Math.cos(P.pitch), e = Math.sin(P.pitch); return (x, y, z = 0, k) => { const X = x * a + z * b, Z = z * a - x * b, Y = y * d + Z * e; return k ? [X, Y, k] : [X, Y]; }; };

function backHair(c, P) {
  c.save(); headXf(c, P); const R = rot(P), s = P.sw, g = c.createLinearGradient(0, 60, 0, 235); g.addColorStop(0, H2); g.addColorStop(.35, '#263a62'); g.addColorStop(1, '#3fa9ac');
  const tip = (x, y, k) => { const q = R(x, y, -50); return [q[0] + s * k, q[1], 1]; };
  shape(c, [R(-190, -60, -30), R(-216, 40, -40), R(-224, 120, -40), tip(-246, 206, 1.1), R(-190, 178, -45), tip(-186, 240, 1.2), R(-130, 190, -50), tip(-112, 246, 1), R(-40, 200, -50), R(40, 200, -50), tip(108, 246, 1), R(130, 190, -50), tip(190, 238, 1.2), R(192, 176, -45), tip(248, 200, 1.1), R(224, 116, -40), R(216, 40, -40), R(190, -60, -30)], g, 3);
  for (let i = 0; i < 12; i++) { const x = -205 + i * 37; line(c, [R(x * .95, 60, -40), R(x * 1.03, 140, -45), tip(x * 1.04, 196 + rnd(i) * 20, .9)], 1.6, i % 3 ? '#131a36' : MINT); }
  c.restore();
}
function eye(c, P, R, side) {
  const p = R(side * 70, 71, 118), fx = clamp(Math.cos(P.yaw - side * -.45) / Math.cos(.45), .7, 1.08);
  c.save(); c.translate(p[0], p[1]); c.scale(fx * side, 1); const o = clamp(side < 0 && P.wink ? 1 - P.wink : P.open, 0, 1.15);
  if (P.joy > .5 || (P.wink > .5 && side < 0)) { taper(c, [[-34, 14], [-18, -9], [4, -15], [24, -5], [37, 16]], 5.4, '#4a2b45'); line(c, [[34, 8], [45, 4]], 3, '#4a2b45'); c.restore(); return; }
  const top = lerp(17, -43, o), bot = lerp(19, 38, o), iy = lerp(16, -10, o), oy = lerp(12, -8, o), lid = [[-31, iy + 6], [-22, lerp(16, -30, o)], [0, top], [23, lerp(17, -30, o)], [36, oy]], pth = [...lid, [30, lerp(17, 24, o)], [8, bot], [-16, bot - 3], [-28, lerp(17, 18, o)]];
  if (o > .08) shape(c, pth, '#ffffff', 0, () => {
    const lx = P.look[0] * 9 * side, ly = P.look[1] * 8, r = 1 - P.shock * .25; c.save(); c.translate(lx, 1 + ly); c.scale(r, r);
    ell(c, 0, 0, 26, 35, '#1d5a70'); const g = c.createLinearGradient(0, -32, 0, 33); g.addColorStop(0, '#1f6f86'); g.addColorStop(.45, '#35b3ae'); g.addColorStop(1, '#a5f3da'); ell(c, 0, 0, 23, 32, g);
    ell(c, 0, 1, 11.5, 16, '#ff9a72'); ell(c, 0, 0, 8.5, 12.5, '#46233f');
    c.beginPath(); c.ellipse(0, 2, 17, 25, 0, .25 * PI, .75 * PI); c.strokeStyle = '#dffff4'; c.lineWidth = 3; c.stroke();
    c.scale(side, 1); ell(c, -10, -15, 8, 9.5, '#fff', .3); ell(c, 11, 14, 4, 4.6, '#fff'); c.restore();
    c.globalAlpha = .3; shape(c, [[-36, -50], [40, -50], [38, oy + 9], [0, top + 15], [-34, iy + 14]], '#5a4f8a', 0);
  });
  shape(c, ribbon(lid, u => 1.6 + 5.6 * Math.sin(PI * clamp(u * .82 + .06)) ** .8 + (u > .8 ? 1.5 : 0)), '#3a2340', 0);
  taper(c, [[26, oy - 9], [38, oy - 1], [48, oy - 8]], 4, '#3a2340'); taper(c, [[-22, lerp(4, -43, o)], [2, lerp(0, -55, o)], [27, lerp(4, -41, o)]], 1.5, '#a0688a');
  if (o > .2) taper(c, [[-8, bot + 2], [12, bot + 2], [29, lerp(17, 26, o)]], 1.4, '#c98aa6'); c.restore();
}
function mouth(c, P, R) {
  const p = R(0, 133, 130), { mw, mh, sm } = P; c.save(); c.translate(p[0], p[1]); c.scale(Math.cos(P.yaw), 1);
  if (mh < 5) { const w = 17 + sm * 7; taper(c, [[-w, -sm * 6], [-w * .4, 2 + sm * 2], [w * .4, 2 + sm * 2], [w, -sm * 6]], 2.4, '#8a3f5a'); if (P.neko > .5) { c.clearRect(0, 0, 0, 0); } }
  else { const w = mw / 2, u = -4 - sm * 4; shape(c, [[-w, u], [-w * .45, u + 3.5], [w * .45, u + 3.5], [w, u], [w * .72, u + mh * .66], [0, u + mh], [-w * .72, u + mh * .66]], '#d9535c', 2.6, () => { ell(c, 0, u + mh * 1.02, w * .72, mh * .46, '#ff9d8c'); if (mw > 32) shape(c, [[-w, u - 6], [w, u - 6], [w * .7, u + 8], [0, u + 9.5], [-w * .7, u + 8]], '#fff', 0); }, '#7a2f4e'); }
  c.restore();
}
function headFront(c, P, t) {
  c.save(); headXf(c, P); const R = rot(P), s = P.sw;
  // 顔
  const face = [R(-136, -40, 40), R(-141, 40, 45), R(-133, 92, 58), R(-98, 137, 84), R(-40, 168, 104), R(0, 177, 112), R(40, 168, 104), R(98, 137, 84), R(133, 92, 58), R(141, 40, 45), R(136, -40, 40), R(0, -110, 60)];
  const tips = [[-146, 50], [-108, 33], [-99, 4], [-92, 31], [-50, 22], [-43, -16], [-37, 21], [6, 17], [13, -22], [20, 17], [62, 22], [70, -8], [77, 25], [112, 34], [146, 50]];
  shape(c, face, SK, 3, () => {
    shape(c, [R(-150, -120, 60), ...tips.map(([x, y]) => { const q = R(x, Math.max(y, 12) + 15, 105); return [q[0] - 5, q[1], 1]; }), R(150, -120, 60)], SK2, 0);
    shape(c, [R(-140, 0, 40), R(-122, 60, 62), R(-114, 106, 68), R(-72, 150, 88), R(-100, 190, 60), R(-190, 120, 20)], SK2, 0);
    for (const k of [-1, 1]) { const q = R(k * 94, 112, 92), g = c.createRadialGradient(q[0], q[1], 2, q[0], q[1], 40); c.globalAlpha = P.blush; g.addColorStop(0, '#ff8f88'); g.addColorStop(1, '#ff8f8800'); c.fillStyle = g; c.fillRect(q[0] - 45, q[1] - 30, 90, 60); c.globalAlpha = clamp(P.blush * 1.5 - .55); for (let i = -2; i < 3; i++) line(c, [[q[0] + i * 9 + 4, q[1] - 7], [q[0] + i * 9 - 4, q[1] + 7]], 2, '#ee6a72'); c.globalAlpha = 1; }
  });
  const n = R(3, 106, 138); taper(c, [[n[0] - 3, n[1] - 3], [n[0], n[1]], [n[0] + 4, n[1] + 1]], 2, '#b36a86'); mouth(c, P, R);
  for (const k of [-1, 1]) eye(c, P, R, k);
  // 前髪と頭
  const tip = (x, y, k = 1) => { const q = R(x, y, 112); return [q[0] + s * .22 * k, q[1], 1]; }, val = (x, y) => { const q = R(x, y, 112); return [q[0] + s * .15, q[1], 1]; };
  const cap = [R(-198, 62, -10), R(-212, -20, -10), R(-196, -112, -10), R(-138, -186, -10), R(-62, -222, -10), R(0, -229, -10), R(62, -222, -10), R(138, -186, -10), R(196, -112, -10), R(212, -20, -10), R(198, 62, -10), [...R(152, 50, 60), 1], ...tips.slice().reverse().map(([x, y]) => y < 10 ? val(x, y) : tip(x, y)), [...R(-152, 50, 60), 1]];
  const wh = R(16, -150, 70);
  shape(c, cap, H1, 3.4, () => {
    // 影側の濃い髪
    const e = [[-70, 60], [-96, 0], [-84, -20], [-104, -60], [-70, -92], [-84, -118], [-30, -150], [30, -172], [96, -166], [130, -128], [150, -90], [176, -96], [230, -160]].map(([x, y], i) => R(x, y, 70, i % 2));
    shape(c, [[-260, 90], ...e, [240, -270], [-260, -270]], H2, 0);
    // 天使の輪
    const ring = []; for (let i = 0; i <= 16; i++) { const a = lerp(-.62, .95, i / 16); ring.push(R(Math.sin(a) * 150, -72 - Math.cos(a) * 26 + (i % 2 ? 15 : -4), 95, 1)); } for (let i = 16; i >= 0; i--) { const a = lerp(-.62, .95, i / 16); ring.push(R(Math.sin(a) * 148, -60 - Math.cos(a) * 24 + (i % 2 ? 20 : 6), 95, 1)); } shape(c, ring, '#a9a5cf', 0);
    // 毛の流れ
    for (let i = 0; i < 26; i++) { const u = i / 25, x = lerp(-205, 205, u) + (rnd(i) - .5) * 12, d = Math.abs(x) / 205, ey = lerp(14, 60, d * d) - rnd(i + 3) * 60, q = tip(x * .97, ey, .8), m = R(x * .66 + 5, lerp(-74, -84, d) - rnd(i + 8) * 10, 105), st = .3 + rnd(i + 11) * .6, a = [lerp(wh[0], m[0], st), lerp(wh[1], m[1], st)]; taper(c, [a, m, q], .8 + rnd(i + 5) * 1.5, x < -80 ? '#0f1630' : i % 5 === 0 ? H3 : '#2b3158'); }
    for (let i = 0; i < 9; i++) { const a = lerp(-1.5, 1.4, i / 8) + rnd(i) * .12, r = .35 + rnd(i + 4) * .3; taper(c, [R(16 + Math.sin(a) * 110 * r, -150 - Math.cos(a) * 40 * r, 60), R(Math.sin(a) * 135, -112 - Math.cos(a) * 66, 50), R(Math.sin(a) * 200, -40 - Math.cos(a) * 185, 0)], 1.3, a < 0 ? '#101732' : '#34406b'); }
    taper(c, [R(18, -196, 40), wh, R(6, -112, 90), R(-14, -84, 100)], 3, '#141b38'); taper(c, [wh, R(50, -128, 85), R(76, -92, 95)], 2.4, '#141b38');
  });
  // 前髪の割れ目
  for (const [x, y, l] of [[-99, 4, 66], [-43, -16, 74], [13, -22, 84], [70, -8, 70]]) { const a = tip(x, y + 1), b = R(x * .74 + 4, y - l, 118); taper(c, [b, R(x * .92, y - l * .5, 118), a], 2.2, INK); }
  // 横の髪
  for (const k of [-1, 1]) {
    const g = c.createLinearGradient(0, 60, 0, 238); g.addColorStop(0, k < 0 ? H2 : H1); g.addColorStop(.45, k < 0 ? '#2a4068' : '#5a7596'); g.addColorStop(1, MINT);
    const q = (x, y, z, w) => { const v = R(k * x, y, z); return [v[0] + s * w, v[1]]; };
    strand(c, [q(186, -120, 10, 0), q(176, -50, 40, 0), q(186, 40, 40, .1), q(178, 130, 40, .5), q(196, 222, 30, 1.15)], 24, g, 2.8);
    strand(c, [q(120, -130, 60, 0), q(143, -56, 75, 0), q(152, 30, 78, .08), q(143, 122, 72, .45), q(122, 214, 60, 1.05)], 21, g, 2.8, () => { taper(c, [q(146, -30, 78, 0), q(156, 50, 80, .1), q(148, 140, 74, .5)], 2.4, k < 0 ? '#0f1630' : H3); });
    strand(c, [q(150, 10, 70, 0), q(166, 90, 60, .3), q(160, 170, 55, 1), q(176, 236, 50, 1.6)], 5.5, g, 1.8);
  }
  const ah = R(14, -212, 0); strand(c, [ah, [ah[0] + 4 + s * .2, ah[1] - 46], [ah[0] + 42 + s * .7, ah[1] - 72], [ah[0] + 92 + s * 1.3, ah[1] - 44]], 10, H1, 3);
  // ヘッドホン
  const band = [[-207, 18, 0], [-206, -70, 8], [-168, -160, 14], [-92, -206, 18], [0, -219, 20], [92, -206, 18], [168, -160, 14], [206, -70, 8], [207, 18, 0]].map(q => R(...q));
  for (const k of [-1, 1]) { const b = R(k * 128, -186, 10), d = R(k * 60, -216, 14), a = R(k * 136, -276, -6), f = P.earf * k * 3; shape(c, [[...d, 1], [a[0] - k * 22 + f, a[1] + 12], [a[0] + f, a[1], 1], [a[0] + k * 15 + f, a[1] + 22], [...b, 1]], CREAM, 3.2, () => { shape(c, [[d[0] + k * 20, d[1] + 6, 1], [a[0] - k * 8 + f, a[1] + 26, 1], [b[0] - k * 12, b[1] + 6, 1]], CO, 0); if (k < 0) { c.globalAlpha = .45; ell(c, a[0] - 34, a[1] + 60, 30, 70, '#6f8fd8', .3); c.globalAlpha = 1; } }); }
  shape(c, ribbon(band, u => 15), CREAM, 3.4, () => { shape(c, ribbon(band.map(q => [q[0] * .965, q[1] * .965 + 3]), u => 7), CREAM2, 0); shape(c, ribbon(band.slice(0, 4), u => 18), '#a5b8ea88', 0); });
  for (const k of [-1, 1]) { const q = R(k * 208, 38, 12), w = clamp(30 + k * P.yaw * 34, 16, 48); ell(c, q[0], q[1], w + 7, 57, INK); ell(c, q[0], q[1], w + 4, 54, k < 0 ? CO2 : CO); ell(c, q[0] + k * 9, q[1] - 1, w - 3, 43, INK); ell(c, q[0] + k * 9, q[1] - 1, w - 5.5, 40.5, k < 0 ? CREAM2 : CREAM); ell(c, q[0] + k * 10, q[1], w * .42, 20, k < 0 ? '#4fb7b9' : MINT); }
  // はねた毛
  const f = (p, w, col) => strand(c, p, w, col, 1.6);
  const w0 = R(10, -222, 0); 
  const w1 = R(-214, 120, -30); f([w1, [w1[0] - 34 + s * .5, w1[1] + 52], [w1[0] - 66 + s * 1.3, w1[1] + 66], [w1[0] - 78 + s * 2.2, w1[1] + 30 + s * .3]], 3, H2);
  const w2 = R(214, 120, -30); f([w2, [w2[0] + 26 + s * .5, w2[1] + 60], [w2[0] + 56 + s * 1.3, w2[1] + 84], [w2[0] + 72 + s * 2, w2[1] + 58]], 3, '#3b567c');
  c.restore();
}
// マイク。原点=頭の球の中心、軸は下向き。s=大きさ sh=軸の見える割合
function mic(c, M) {
  c.save(); c.translate(M.x, M.y); c.rotate(M.a); c.scale(M.s, M.s); const L = 235 * M.sh, r = 46;
  shape(c, [[-29, 30, 1], [29, 30, 1], [20, 40 + L, 1], [-20, 40 + L, 1]], '#28345c', 3, () => { c.fillStyle = '#161e3c'; c.fillRect(-40, 0, 30, 400); c.fillStyle = '#5d72a8'; c.fillRect(11, 0, 5, 400); c.fillStyle = '#0f1530'; c.fillRect(-40, 26 + L, 80, 5); });
  c.restore();
}
function micBall(c, M) {
  c.save(); c.translate(M.x, M.y); c.rotate(M.a); c.scale(M.s, M.s); const r = 46;
  shape(c, [[-36, 26, 1], [36, 26, 1], [30, 48, 1], [-30, 48, 1]], CO, 3);
  ell(c, 0, 0, r + 1.8, r + 1.8, INK); c.beginPath(); c.arc(0, 0, r, 0, 7); c.save(); c.clip(); c.fillStyle = '#1b2546'; c.fillRect(-60, -60, 120, 120); ell(c, 14, -14, 40, 38, '#33426f');
  c.lineWidth = 1; c.strokeStyle = '#8fa3d8'; c.globalAlpha = .6; for (let i = -5; i < 6; i++) { const k = i * 9; c.beginPath(); c.ellipse(0, 0, Math.abs(k) + .1, r, 0, i < 0 ? PI / 2 : -PI / 2, i < 0 ? PI * 1.5 : PI / 2); c.stroke(); c.beginPath(); c.ellipse(0, k, Math.sqrt(Math.max(0, r * r - k * k)), 5, 0, 0, PI); c.stroke(); } c.globalAlpha = 1; ell(c, 17, -21, 11, 6, '#b7c6ee', -.6); c.restore(); c.restore();
  c.save(); c.translate(M.x, M.y); c.rotate(M.a); c.scale(M.s, M.s); shape(c, ribbon([[-46, 9], [0, 19], [46, 9]], () => 4.5), '#4a5c92', 2); c.restore();
}
function fist(c, M) {                              // マイクを握る手
  c.save(); c.translate(M.x, M.y); c.rotate(M.a); c.scale(M.s * M.hz, M.s * M.hz); c.translate(0, M.gy / M.hz);
  shape(c, [[-30, -46], [-58, -34], [-70, 8], [-60, 52], [-28, 58], [-8, 20]], SK, 3, () => ell(c, -66, 30, 26, 50, SK2));
  for (let i = 3; i >= 0; i--) { const y = -30 + i * 25, x1 = [34, 38, 36, 30][i]; caps(c, [-34, y + 2], [x1 - 12, y + 5], 15.5, INK); caps(c, [-34, y + 2], [x1 - 12, y + 5], 12.8, SK); caps(c, [-36, y + 8], [x1 - 16, y + 11], 5, SK2); caps(c, [-34, y - 1], [x1 - 13, y + 2], 8, SK); ell(c, x1 - 6, y + 5, 6.5, 7.5, CO, .1); }
  caps(c, [-36, -48], [6, -57], 15, INK); caps(c, [-36, -48], [6, -57], 12.2, SK); ell(c, 13, -59, 7, 6, CO, -.2); c.restore();
}
function hand(c, x, y, s, rt, ext, flip = 1) {     // ひらいた手。ext=[親,人,中,薬,小] 0..1
  c.save(); c.translate(x, y); c.rotate(rt); c.scale(s * flip, s);
  const base = [[-27, -14], [-24, -34], [-8, -39], [9, -37], [24, -30]], ang = [-1.0, -.2, -.03, .13, .32], len = [34, 44, 50, 45, 35], rr = [11, 10.5, 10.8, 10.4, 9.4], curl = [];
  const seg = base.map((b, i) => { const l = len[i] * Math.max(.14, ext[i]), a = ang[i] * (.5 + ext[i] * .5); return [b, [b[0] + Math.sin(a) * l, b[1] - Math.cos(a) * l], rr[i]]; });
  const palm = [[-28, -34], [0, -42], [30, -32], [31, 8], [18, 34], [-16, 34], [-31, 6]];
  for (const [a, b, r] of seg) caps(c, a, b, r + 2.6, INK); shape(c, palm, SK, 5);
  for (const [a, b, r] of seg) caps(c, a, b, r, SK); shape(c, palm, SK, 0, () => { ell(c, -26, 24, 30, 26, SK2); });
  for (let i = 1; i < 4; i++) line(c, [[(base[i][0] + base[i + 1][0]) / 2, -33], [(base[i][0] + base[i + 1][0]) / 2 + (ang[i] + ang[i + 1]) * 5, -48]], 2, '#8a5a80');
  ext.forEach((e, i) => { if (i && e < .5) { const b = base[i]; caps(c, [b[0], b[1] - 6], [b[0], b[1] + 14], rr[i] + 2, INK); caps(c, [b[0], b[1] - 6], [b[0], b[1] + 14], rr[i] - .4, SK); } });
  line(c, [[-16, -8], [-6, 6], [-9, 22]], 1.8, '#c98fa4'); line(c, [[-12, -14], [6, -10], [22, -16]], 1.8, '#c98fa4'); c.restore();
}
function sleeve(c, a, e, b, w0, w1, dark) {        // 円を連ねて描く（肘を曲げても線がねじれない）
  const n0 = 44, at = u => [0, 1].map(k => (1 - u) ** 2 * a[k] + 2 * u * (1 - u) * (e[k] * 1.5 - (a[k] + b[k]) * .25) + u * u * b[k]), w = u => lerp(w0, w1, u) * (1 + .16 * Math.sin(PI * u)) * (u > .88 ? 1 - .22 * (u - .88) / .12 : 1);
  const discs = (m = 0, dx = 0, dy = 0, k = 1) => { c.beginPath(); for (let i = 0; i <= n0; i++) { const u = i / n0, q = at(u), r = w(u) * k + m; c.moveTo(q[0] + dx + r, q[1] + dy); c.arc(q[0] + dx, q[1] + dy, r, 0, 2 * PI); } };
  const p0 = at(.93), d = [b[0] - p0[0], b[1] - p0[1]], l = Math.hypot(...d) || 1, n = [-d[1] / l, d[0] / l];
  c.fillStyle = INK; discs(1.9); c.fill(); c.fillStyle = dark ? CO2 : CO; discs(-1.9); c.fill();
  c.save(); discs(-1.9); c.clip();
  if (dark) { c.fillStyle = '#a3486f'; discs(0, 16, 30, .8); c.fill(); }
  else { c.fillStyle = CO2; discs(0, -34, 26, .74); c.fill(); }
  for (const [u, s] of [[.42, 1], [.6, 1], [.76, -1]]) { const q = at(u), q2 = at(u + .02), m = Math.hypot(q2[0] - q[0], q2[1] - q[1]) || 1, N = [-(q2[1] - q[1]) / m * s, (q2[0] - q[0]) / m * s], r = w(u); taper(c, [[q[0] + N[0] * r, q[1] + N[1] * r], [q[0] + N[0] * r * .6 + 4, q[1] + N[1] * r * .6 + 7], [q[0] + N[0] * r * .15, q[1] + N[1] * r * .15 + 4]], 2.6, '#8f3d63'); }
  c.restore();
  const ca = Math.atan2(e[1] - a[1], e[0] - a[0]); if (dark !== 0) ell(c, a[0] - Math.cos(ca) * w0 * .1, a[1] - Math.sin(ca) * w0 * .1, w0 * .5, w0 * .88, dark ? CO2 : CO, ca);
  const k = [d[0] / l, d[1] / l], cu = [[b[0] + n[0] * w1 * .74 - k[0] * w1 * .35, b[1] + n[1] * w1 * .74 - k[1] * w1 * .35, 1], [b[0] + n[0] * w1 * .66 + k[0] * w1 * .3, b[1] + n[1] * w1 * .66 + k[1] * w1 * .3, 1], [b[0] - n[0] * w1 * .66 + k[0] * w1 * .3, b[1] - n[1] * w1 * .66 + k[1] * w1 * .3, 1], [b[0] - n[0] * w1 * .74 - k[0] * w1 * .35, b[1] - n[1] * w1 * .74 - k[1] * w1 * .35, 1]];
  shape(c, cu, CREAM, 3.2, () => { for (let i = -3; i < 4; i++) line(c, [[b[0] + n[0] * w1 * i * .2 - k[0] * w1, b[1] + n[1] * w1 * i * .2 - k[1] * w1], [b[0] + n[0] * w1 * i * .2 + k[0] * w1, b[1] + n[1] * w1 * i * .2 + k[1] * w1]], 2, '#a9bbe6'); });
}
function legs(c, P) {
  for (const k of [-1, 1]) {
    const f = [540 + k * 66, 1690 - (k < 0 ? P.stepL : P.stepR)], h = [P.hip[0] + k * 62, P.hip[1] + 10], kn = [lerp(h[0], f[0], .5) + k * 5, lerp(h[1], f[1], .48)];
    shape(c, ribbon([h, kn, [f[0], f[1] - 20]], u => lerp(50, 31, u) + (u > .55 ? 5 * Math.sin((u - .55) / .45 * PI) : 0)), SK, 3.2, () => { c.fillStyle = SK2; c.beginPath(); c.rect(h[0] - 70, h[1] - 40, 140, 105); c.fill(); shape(c, ribbon([[h[0] - 38, h[1]], [kn[0] - 32, kn[1]], [f[0] - 24, f[1]]], () => 17), SK2, 0); });
    const s0 = f[1] - 118; shape(c, [[f[0] - 41, s0, 1], [f[0], s0 + 9], [f[0] + 41, s0, 1], [f[0] + 40, s0 + 46], [f[0] + 36, f[1] + 6, 1], [f[0] - 36, f[1] + 6, 1], [f[0] - 40, s0 + 46]], '#f8f8ff', 3.2, () => { ell(c, f[0] - 40, s0 + 70, 30, 90, '#a9c1ee'); for (const y of [20, 38]) line(c, [[f[0] - 50, s0 + y], [f[0], s0 + y + 9], [f[0] + 50, s0 + y]], 8, y < 30 ? '#4fc4b8' : CO); line(c, [[f[0] - 20, s0 + 78], [f[0] + 12, s0 + 84], [f[0] + 36, s0 + 76]], 2, '#8ea6da'); });
    const y = f[1], x = f[0] + k * 6;
    shape(c, [[x - 44, y - 2], [x, y - 14], [x + 44, y - 2], [x + 54, y + 62], [x + 50, y + 122], [x, y + 146], [x - 50, y + 122], [x - 54, y + 62]], '#dfe6fa', 3.6, () => ell(c, x - 50, y + 90, 40, 80, '#8fa9e0'));
    shape(c, [[x - 38, y + 2], [x, y - 8], [x + 38, y + 2], [x + 45, y + 60], [x + 40, y + 106], [x, y + 126], [x - 40, y + 106], [x - 45, y + 60]], '#ffffff', 2.8, () => { ell(c, x - 42, y + 60, 28, 90, '#b4c8f2'); shape(c, [[x - 44, y + 84], [x, y + 72], [x + 44, y + 84], [x + 40, y + 140], [x - 40, y + 140]], CO, 2.6, () => ell(c, x - 38, y + 112, 26, 34, CO2)); });
    for (let i = 0; i < 4; i++) { const yy = y + 12 + i * 15, w = 16 + i * 2; line(c, [[x - w, yy], [x + w, yy + 9]], 5.5, INK); line(c, [[x + w, yy], [x - w, yy + 9]], 5.5, INK); line(c, [[x - w, yy], [x + w, yy + 9]], 3, '#fff'); line(c, [[x + w, yy], [x - w, yy + 9]], 3, '#fff'); }
    ell(c, x, y - 2, 34, 10, '#2c3a66');
  }
}
function torso(c, P, t) {
  const [hx, hy] = P.hip, [cx, cy] = P.chest, s = P.cs, sw = P.skirt;
  // スカート
  const w = 238, y1 = hy + 48, n = 10, hem = Array.from({ length: n + 1 }, (_, i) => { const u = i / n * 2 - 1; return [hx + u * w + sw * (1 - .3 * Math.abs(u)), y1 + (1 - u * u) * 26 + (i % 2 ? 9 : -5) - Math.abs(sw) * .12 * u * Math.sign(sw), 1]; });
  shape(c, [[hx - 172, hy - 130, 1], [hx + 172, hy - 130, 1], ...hem.slice().reverse()], '#4a63a8', 3.6, () => {
    hem.forEach((q, i) => { if (i % 2 && i < n) shape(c, [[lerp(hx, q[0], .72), hy - 130, 1], [q[0], q[1] + 4, 1], [hem[i + 1][0], hem[i + 1][1] + 4, 1]], '#273768', 0); });
    c.globalAlpha = .55; shape(c, [[hx - 260, hy - 130], [hx - 60, hy - 130], [hx - 96, y1 + 50], [hx - 260, y1 + 50]], '#1f2c58', 0); c.globalAlpha = 1; line(c, hem.map(q => [q[0], q[1] - 17, 1]), 5, MINT); hem.forEach(q => line(c, [[lerp(hx, q[0], .72), hy - 130], q], 2.4));
  });
  // パーカー
  const B = (x, y) => [lerp(cx, hx, clamp((y + 60) / 380)) + x * lerp(s, 1, clamp((y + 60) / 380)), lerp(cy, hy, y / 380 + .0)], hb = P.hip[1] - 62;
  shape(c, [B(-120, -130), B(-206, -70), B(-214, 60), B(-222, 200), [hx - 208, hb - 22], [hx - 176, hb + 4, 1], [hx, hb + 26], [hx + 176, hb + 4, 1], [hx + 208, hb - 22], B(222, 200), B(214, 60), B(206, -70), B(120, -130)], CO, 3.8, () => {
    shape(c, [[cx - 330, cy - 150], B(-60, -90), B(-94, 40), B(-70, 120), B(-120, 200), B(-92, 290), [hx - 130, hb + 40], [hx - 330, hb + 40]], CO2, 0);
    c.save(); c.globalAlpha = 1; ell(c, P.hx - 26, P.hy + P.hs * 74, P.hs * 150, P.hs * 134, CO2, P.roll); c.restore();
    // 胸の肉球
    const p = B(36, 178); c.save(); c.translate(p[0], p[1]); c.rotate(-.05); shape(c, [[0, -16], [30, 8], [20, 32], [0, 26], [-20, 32], [-30, 8]], CREAM, 0); ell(c, -34, -16, 10, 13, CREAM, -.5); ell(c, -13, -33, 10, 14, CREAM, -.15); ell(c, 13, -33, 10, 14, CREAM, .15); ell(c, 34, -16, 10, 13, CREAM, .5); c.restore();
    for (const [a, b, d] of [[[-200, 210], [-140, 236], [-104, 224]], [[214, 150], [160, 190], [128, 184]], [[206, 60], [168, 100], [150, 150]], [[-60, 316], [0, 300], [70, 314]], [[196, 262], [150, 282], [100, 276]]]) taper(c, [B(...a), B(...b), B(...d)], 3, '#8f3d63');
  });
  const hm = [[hx - 178, hb - 2, 1], [hx, hb + 20], [hx + 178, hb - 2, 1], [hx + 168, hb + 36, 1], [hx, hb + 60], [hx - 168, hb + 36, 1]]; shape(c, hm, CREAM, 3.4, () => { ell(c, hx - 150, hb + 20, 90, 60, CREAM2); for (let i = -11; i < 12; i++) line(c, [[hx + i * 16, hb - 10], [hx + i * 15.4, hb + 70]], 2, '#a9bbe6'); });
  // フードと首
  shape(c, [B(-176, -76), B(-150, -128), B(0, -150), B(150, -128), B(176, -76), B(120, 6), B(48, 58), B(0, 72), B(-48, 58), B(-120, 6)], CO, 3.8, () => { shape(c, [B(-200, -150), B(60, -150), B(40, -20), B(-30, 80), B(-200, 60)], CO2, 0); });
  shape(c, [B(-108, -100), B(0, -130), B(108, -100), B(74, -22), B(0, 34), B(-74, -22)], '#8b3a62', 3); shape(c, [B(-56, -120), B(56, -120), B(46, -34), B(0, -2), B(-46, -34)], SK2, 2.8);
  taper(c, [B(-30, -30), B(0, -14), B(30, -30)], 2, '#a87a9a');
  for (const k of [-1, 1]) { const a = B(k * 44, 40), q = P.sw * .5; line(c, [a, [a[0] + k * 6 + q * .5, a[1] + 58], [a[0] + k * 3 + q, a[1] + 112]], 8.5, INK); line(c, [a, [a[0] + k * 6 + q * .5, a[1] + 58], [a[0] + k * 3 + q, a[1] + 112]], 4.5, CREAM); caps(c, [a[0] + k * 3 + q, a[1] + 108], [a[0] + k * 3 + q * 1.1, a[1] + 126], 6, '#4fc4b8'); }
}
