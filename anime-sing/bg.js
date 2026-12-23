// 背景: 屋上を高い位置から見下ろす。3Dの点をカメラで投影して描く（動かないので最初に1回だけ描く）
const BGM = 160;                                    // 画面の外側の余白
function makeBG() {
  const c = canvas(W + BGM * 2, H + BGM * 2); c.translate(BGM, BGM);
  const C = [0, 1.95, .85], P = 48.2 * PI / 180, F = 2250, Y = -.46, RL = .05;
  const cam = ([x, y, z]) => { const X = x * Math.cos(Y) - z * Math.sin(Y), Z = x * Math.sin(Y) + z * Math.cos(Y); const dx = X - C[0], dy = y - C[1], dz = C[2] - Z; return [dx, dy * Math.cos(P) + dz * Math.sin(P), dz * Math.cos(P) - dy * Math.sin(P)]; };
  const pr = q => { const [a, b, d] = cam(q), u = a * F / d, v = -b * F / d; return [540 + u * Math.cos(RL) - v * Math.sin(RL), 960 + u * Math.sin(RL) + v * Math.cos(RL), 1]; };
  // 手前の面で切ってから投影する
  const poly = (pts, fill, lw = 0, col = '#8fa9d6') => { let o = []; pts.forEach((a, i) => { const b = pts[(i + 1) % pts.length], da = cam(a)[2] - .15, db = cam(b)[2] - .15; if (da > 0) o.push(a); if (da * db < 0) { const u = da / (da - db); o.push(a.map((v, k) => lerp(v, b[k], u))); } }); if (o.length < 3) return; c.beginPath(); o.map(pr).forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); } if (lw) { c.strokeStyle = col; c.lineWidth = lw; c.lineJoin = 'round'; c.stroke(); } };
  const seg = (a, b, lw, col) => { if (cam(a)[2] < .15 || cam(b)[2] < .15) return; const p = pr(a), q = pr(b); c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(q[0], q[1]); c.strokeStyle = col; c.lineWidth = lw; c.stroke(); };
  const box = (x0, x1, y0, y1, z0, z1, top, front, side, lw, col) => {
    poly([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], front, lw, col);
    poly([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], side, lw, col);
    poly([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], top, lw, col);
  };
  // 街
  const g = c.createLinearGradient(0, -100, 0, 1000); g.addColorStop(0, '#f7e4ea'); g.addColorStop(.35, '#dfe6f8'); g.addColorStop(1, '#a9c4ee'); c.fillStyle = g; c.fillRect(-BGM, -BGM, W + 2 * BGM, H + 2 * BGM);
  let g0; const G = -30, blds = [];
  for (let zi = 0; zi < 26; zi++) for (let xi = -16; xi < 20; xi++) { const i = zi * 97 + xi * 13 + 500, w = 2.6 + rnd(i) * 1.6, z = -6 - zi * 5; blds.push([xi * 4.6 + rnd(i + 1), z, w, 2.4 + rnd(i + 2) * 1.8, 3 + rnd(i + 3) ** 2 * 15, i]); }
  blds.sort((a, b) => a[1] - b[1]);
  for (const [x, z, w, d, h, i] of blds) {
    const f = clamp((-z - 5) / 90), mix = (a, b) => `rgb(${a.map((v, k) => Math.round(lerp(v, b[k], f * .8))).join()})`, hz = [240, 228, 240];
    const warm = rnd(i + 5) < .22, top = warm ? mix([255, 196, 176], hz) : mix([247, 249, 255], hz), y1 = G + h;
    box(x, x + w, G, y1, z - d, z, top, mix([160, 188, 234], hz), mix([126, 160, 218], hz), 1.2, mix([108, 138, 200], hz));
    if (f < .75) for (let r = 1; r < h / 1.1; r++) for (let k = 0; k < 4; k++) { const a = x + w * (.12 + k * .21), b = y1 - r * 1.05; poly([[a, b, z], [a + w * .13, b, z], [a + w * .13, b + .55, z], [a, b + .55, z]], rnd(i + r * 7 + k) < .16 ? mix([255, 232, 214], hz) : mix([206, 222, 248], hz)); }
    if (rnd(i + 6) < .5) box(x + w * .3, x + w * .62, y1, y1 + .7, z - d * .7, z - d * .35, mix([255, 255, 255], hz), mix([184, 205, 240], hz), mix([150, 180, 228], hz), 1, mix([120, 150, 208], hz));
  }
  g0 = c.createLinearGradient(0, 300, 1000, 0); g0.addColorStop(0, 'rgba(250,246,252,.96)'); g0.addColorStop(.45, 'rgba(248,244,252,.72)'); g0.addColorStop(1, 'rgba(246,244,254,.22)'); c.fillStyle = g0; c.fillRect(-BGM, -BGM, W + 2 * BGM, H + 2 * BGM);
  // 屋上の床
  const E = -1.3, fl = [[-6, 0, E], [6, 0, E], [6, 0, 6], [-6, 0, 6]];
  box(-6, 6, -.6, 0, E - .02, E, '#fff', '#c5d7f5', '#c5d7f5'); poly(fl, '#f3f3fa');
  for (let i = -14; i < 15; i++) { seg([i * .42, 0, E], [i * .42, 0, .1], 2.2, '#c3d2ec'); seg([i * .42, 0, .1], [i * .42, 0, 1.4], 2.6, '#c3d2ec'); }
  for (let i = 0; i < 8; i++) seg([-4, 0, E + .2 + i * .42], [4, 0, E + .2 + i * .42], 2.4, '#c3d2ec');
  for (let i = 0; i < 26; i++) { const x = -2 + rnd(i) * 3.4, z = E + rnd(i + 40) * 2.2, p = pr([x, 0, z]); line(c, [[p[0], p[1]], [p[0] + 12 + rnd(i + 9) * 26, p[1] + 5]], 1.6, '#cbd8ef'); }
  // 建物の影（青い面）
  
  shape(c, [[-200, 1430, 1], [-40, 1405], [30, 1450], [110, 1432, 1], [170, 1530], [250, 1540, 1], [300, 1610], [390, 1630, 1], [430, 1720], [520, 1760, 1], [600, 1850], [700, 1900], [760, 2100, 1], [-200, 2100, 1]], '#a5c3ee', 5, () => { for (const [x, y, r] of [[70, 1560, 34], [190, 1660, 26], [60, 1760, 40], [330, 1800, 30]]) shape(c, [[x - r * 2, y - r * .6], [x, y - r * .5], [x + r * 1.7, y + r * .5], [x + r * .2, y + r * .4]], '#f3f3fa', 4, null, '#fbd9d2'); }, '#fbd9d2');
  // ふちの低い壁と手すり
  box(-6, 6, 0, .16, E, E + .13, '#ffffff', '#d2dff6', '#bdd0f1', 2.4, '#7f9bd0');
  for (let i = -9; i < 10; i++) box(i * .5, i * .5 + .035, .16, 1.1, E + .04, E + .075, '#fff', '#e9effb', '#a9c0ea', 2, '#7f9bd0');
  for (const y of [.42, .72, 1.02]) box(-6, 6, y, y + .035, E + .045, E + .075, '#fff', '#cfdcf5', '#a9c0ea', 2, '#7f9bd0');
  const face = (x, y, z, r, n = 30) => Array.from({ length: n }, (_, i) => [x + Math.cos(i / n * 2 * PI) * r, y + Math.sin(i / n * 2 * PI) * r, z]);
  const disk = (x, y, z, r) => Array.from({ length: 30 }, (_, i) => [x + Math.cos(i / 15 * PI) * r, y, z + Math.sin(i / 15 * PI) * r]);
  // アンプ
  const ax = -.86, az = -.62; poly([[ax, 0, az], [ax - .5, 0, az + .2], [ax - .5, 0, az + .45], [ax + .3, 0, az + .3], [ax + .42, 0, az + .28]], '#b9cff1');
  box(ax, ax + .42, 0, .4, az, az + .26, '#fff1ec', '#f6c3b4', '#d99aa4', 3, '#6f7fb4');
  poly([[ax + .03, .03, az + .262], [ax + .39, .03, az + .262], [ax + .39, .3, az + .262], [ax + .03, .3, az + .262]], '#e4e9f8', 2, '#6f7fb4');
  poly(face(ax + .21, .165, az + .264, .115), '#8ea6d8', 2, '#6f7fb4'); poly(face(ax + .21, .165, az + .266, .05), '#c5d3f0', 2, '#6f7fb4');
  for (let i = 0; i < 5; i++) poly(face(ax + .08 + i * .065, .35, az + .264, .016, 12), '#fff', 1.6, '#6f7fb4');
  // 鉢植え
  for (const [px, pz, s, k] of [[.98, -.78, 1, 0], [1.3, -.45, .8, 50]]) {
    poly(disk(px - .08, 0, pz + .06, .17 * s), '#b9cff1');
    const a = disk(px, .02, pz, .1 * s).map(pr), b = disk(px, .24 * s, pz, .135 * s).map(pr);
    c.beginPath(); const hull = [...a, ...b].sort((p, q) => p[0] - q[0]), cr = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), half = A => A.reduce((s, p) => { while (s.length > 1 && cr(s.at(-2), s.at(-1), p) <= 0) s.pop(); s.push(p); return s; }, []);
    [...half(hull), ...half(hull.reverse())].forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); c.fillStyle = '#f7c4b4'; c.fill(); c.strokeStyle = '#6f7fb4'; c.lineWidth = 2.6; c.stroke(); poly(disk(px, .24 * s, pz, .135 * s), '#fff3ee', 2.4, '#6f7fb4');
    for (let i = 0; i < 20; i++) { const an = i * 2.4, r = (.06 + .2 * rnd(k + i)) * s, h = (.36 + .3 * rnd(k + i + 7)) * s, p0 = pr([px, .24 * s, pz]), p1 = pr([px + Math.cos(an) * r * .5, h, pz + Math.sin(an) * r * .5]), p2 = pr([px + Math.cos(an) * r * 1.4, h * .92, pz + Math.sin(an) * r * 1.4]); shape(c, ribbon([p0, p1, p2], u => 1.5 + 17 * s * Math.sin(PI * clamp(u * 1.1 - .1)) ** 1.2), i % 3 ? '#9ed6d2' : '#c9eee4', 1.8, null, '#5f86b4'); }
  }
  return c.canvas;
}
