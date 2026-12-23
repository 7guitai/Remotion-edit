// 共通の道具: 補間、曲線、線のある塗り
const INK = '#1b2342', PI = Math.PI, W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, u) => a + (b - a) * u;
const ss = u => { u = clamp(u); return u * u * (3 - 2 * u); };
const back = u => { u = clamp(u); const c = 1.6; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
const win = (t, a, b, i = .2, o = i) => ss((t - a) / i) * (1 - ss((t - b) / o));       // a〜b の間だけ1
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const wob = (t, s = 0) => (Math.sin(t * 1.3 + s) + Math.sin(t * 2.17 + s * 2.3) * .6 + Math.sin(t * .71 + s * 5.1) * .8) / 2.4;
// keys: [時刻, 値, 移動にかける秒数, 'b'(行き過ぎて戻る)]  時刻に動き始める
function track(keys) { return t => { let v = keys[0][1]; for (let i = 1; i < keys.length; i++) { const [a, b, d = .3, e] = keys[i]; if (t <= a) break; v = lerp(v, b, (e ? back : ss)((t - a) / d)); } return v; }; }
// 点を通るなめらかな曲線。[x,y,1] は角
function trace(c, p, closed = true, k = 1 / 6) {
  const n = p.length, at = i => closed ? p[(i + n) % n] : p[clamp(i, 0, n - 1)];
  const tan = i => { const q = at(i); if (q[2]) return [0, 0]; const a = at(i - 1), b = at(i + 1); return [(b[0] - a[0]) * k, (b[1] - a[1]) * k]; };
  c.beginPath(); c.moveTo(p[0][0], p[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) { const a = at(i), b = at(i + 1), s = tan(i), e = tan(i + 1); c.bezierCurveTo(a[0] + s[0], a[1] + s[1], b[0] - e[0], b[1] - e[1], b[0], b[1]); }
  if (closed) c.closePath();
}
// 塗り→影（中だけ）→線
function shape(c, p, fill, lw = 3, inner, ink = INK) {
  trace(c, p); c.fillStyle = fill; c.fill();
  if (inner) { c.save(); c.clip(); inner(c); c.restore(); trace(c, p); }
  if (lw) { c.strokeStyle = ink; c.lineWidth = lw; c.lineJoin = c.lineCap = 'round'; c.stroke(); }
}
function line(c, p, lw = 3, col = INK) { trace(c, p, false); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = c.lineJoin = 'round'; c.stroke(); }
// 太さの変わる線。w は 0..1 の位置→半径
function ribbon(p, w, n = 18) {
  const L = [], R = [], m = p.length - 1, cat = (a, b, c, d, u) => .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3);
  const at = u => { const s = clamp(u) * m, i = Math.min(m - 1, Math.floor(s)), f = s - i, g = j => p[clamp(j, 0, m)]; return [0, 1].map(k => cat(g(i - 1)[k], g(i)[k], g(i + 1)[k], g(i + 2)[k], f)); };
  for (let i = 0; i <= n; i++) { const u = i / n, q = at(u), a = at(u - .01), b = at(u + .01), dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, r = w(u); L.push([q[0] - dy / l * r, q[1] + dx / l * r]); R.push([q[0] + dy / l * r, q[1] - dx / l * r]); }
  L[0][2] = R[0][2] = L[n][2] = R[n][2] = 1; return L.concat(R.reverse());
}
const strand = (c, p, w, fill, lw = 2, inner) => shape(c, ribbon(p, u => w * Math.pow(1 - u, .75) * Math.min(1, .06 + u * 5) + .3), fill, lw, inner);   // 毛先が細い髪の束
const taper = (c, p, w, col = INK) => shape(c, ribbon(p, u => w * Math.sin(PI * clamp(u * .94 + .03)) ** .7), col, 0);                          // 入り抜きのある線
const ell = (c, x, y, rx, ry, fill, rot = 0) => { c.beginPath(); c.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, 2 * PI); c.fillStyle = fill; c.fill(); };
const caps = (c, a, b, r, col) => { c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1] + .01); c.strokeStyle = col; c.lineWidth = r * 2; c.lineCap = 'round'; c.stroke(); };
const canvas = (w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d'); };
