// 黒猫
const CK = '#151b33', CK2 = '#2b3760', GOLD = '#ffb84a';
function catHead(c, o) {                         // 原点=顔の中心、横およそ±100
  const { blink = 0, look = [0, 0], ear = 0, mouth = 0, happy = 0 } = o, fx = look[0] * 9, fy = look[1] * 7;
  for (const s of [-1, 1]) { const e = s > 0 ? ear : -ear * .3; shape(c, [[s * 28, -66, 1], [s * (66 + e * 14), -142 + Math.abs(e) * 16, 1], [s * 97, -30, 1]], CK, 3, null, '#0d1226'); shape(c, [[s * 46, -74, 1], [s * (66 + e * 13), -122 + Math.abs(e) * 15, 1], [s * 82, -56, 1]], '#6d5476', 0); }
  shape(c, [[0, -84], [58, -74], [98, -26], [102, 26], [70, 66], [0, 80], [-70, 66], [-102, 26], [-98, -26], [-58, -74]], CK, 3, () => { ell(c, 52, -70, 74, 30, CK2, .35); ell(c, 34, -58, 74, 32, CK, .35); }, '#0d1226');
  for (const s of [-1, 1]) {
    const x = s * 44 + fx, y = 2 + fy;
    if (blink > .6 || happy > .5) line(c, happy > .5 ? [[x - 21, y + 7], [x, y - 9], [x + 21, y + 7]] : [[x - 21, y - 2], [x, y + 9], [x + 21, y - 2]], 6, GOLD);
    else { c.save(); c.translate(x, y); c.scale(1, 1 - blink); ell(c, 0, 0, 27, 27, '#fff0c8'); ell(c, 0, 1, 24, 25, GOLD); ell(c, 0, 9, 17, 14, '#ffd98a'); ell(c, look[0] * 6, look[1] * 5, 12.5, 16, '#10142a'); ell(c, look[0] * 6 - 6, look[1] * 5 - 8, 5.5, 5.5, '#fff'); c.restore(); }
  }
  const mx = fx * 1.3, my = 33 + fy * 1.2; shape(c, [[mx - 7, my - 4], [mx + 7, my - 4], [mx, my + 4]], '#f08f86', 0);
  if (mouth > .08) shape(c, [[mx - 17, my + 9], [mx, my + 7], [mx + 17, my + 9], [mx + 11, my + 12 + mouth * 22], [mx, my + 14 + mouth * 28], [mx - 11, my + 12 + mouth * 22]], '#ee7468', 2, () => ell(c, mx, my + 18 + mouth * 22, 11, 10, '#ffb0a2'), '#0d1226');
  else line(c, [[mx - 17, my + 8], [mx - 8, my + 14], [mx, my + 7], [mx + 8, my + 14], [mx + 17, my + 8]], 2.6, '#7484b8');
  for (const s of [-1, 1]) for (const k of [0, 1]) line(c, [[mx + s * 52, my + 2 + k * 10], [mx + s * 92, my - 5 + k * 15], [mx + s * 128, my + 2 + k * 21]], 1.8, '#a9b6dc');
}
const catTail = (c, p, w = 13) => shape(c, ribbon(p, u => w * (1 - .3 * u) * Math.sqrt(Math.max(.02, 1 - clamp((u - .9) / .1) ** 2)), 40), CK, 2.5, null, '#0d1226');
function catSit(c, x, y, s, t, o = {}) {          // 足元にすわる
  c.save(); c.translate(x, y); c.scale(s, s); const w = Math.sin(t * 2.6);
  catTail(c, [[48, 128], [110, 138], [142 + w * 10, 84], [128 + w * 26, 28]]);
  shape(c, [[0, 12], [50, 34], [70, 100], [62, 148], [0, 156], [-62, 148], [-70, 100], [-50, 34]], CK, 3, () => ell(c, 50, 76, 20, 48, CK2, -.2), '#0d1226');
  for (const k of [-1, 1]) { shape(c, [[k * 24 - 15, 82], [k * 24 + 15, 82], [k * 22 + 18, 156], [k * 22, 163], [k * 22 - 18, 156]], CK, 2, null, '#39466f'); for (const q of [-5, 5]) line(c, [[k * 22 + q, 153], [k * 22 + q, 160]], 1.6, '#5b6a98'); }
  c.scale(.92, .92); c.rotate((o.tilt || 0)); catHead(c, o); c.restore();
}
function catPeek(c, x, y, s, t, o = {}) {         // 画面の手前に顔を出す
  c.save(); c.translate(x, y); c.scale(s, s); c.rotate(o.tilt || 0);
  catTail(c, [[95, 190], [150, 130], [150 + Math.sin(t * 3) * 14, 40], [176 + Math.sin(t * 3 - .6) * 24, -20]], 12);
  shape(c, [[0, 30], [80, 62], [118, 160], [120, 300], [-120, 300], [-118, 160], [-80, 62]], CK, 2.5, () => ell(c, 92, 150, 22, 70, CK2, -.2), '#0d1226');
  catHead(c, o); for (const k of [-1, 1]) { shape(c, [[k * 72 - 28, 108], [k * 72, 94], [k * 72 + 28, 108], [k * 72 + 26, 240], [k * 72 - 26, 240]], CK, 2, null, '#39466f'); for (const q of [-9, 9]) line(c, [[k * 72 + q, 99], [k * 72 + q, 114]], 2, '#5b6a98'); } c.restore();
}
function catLoaf(c, x, y, s, t, o = {}) {         // 頭の上にのる
  c.save(); c.translate(x, y); c.rotate(o.tilt || 0); const q = o.squash || 0; c.scale(s * (1 + q * .25), s * (1 - q * .3)); const w = Math.sin(t * 5.4);
  catTail(c, [[95, -22], [150, -34], [172 + w * 10, -92], [150 + w * 30, -142]], 12);
  shape(c, [[-118, 26], [-104, -46], [-40, -84], [50, -84], [112, -42], [124, 26], [60, 50], [-60, 50]], CK, 3, () => ell(c, 70, -66, 66, 22, CK2, .35), '#0d1226');
  for (const k of [-1, 1]) { shape(c, [[k * 78 - 20, 24], [k * 78 + 20, 24], [k * 80 + 21, 84 + w * k * 4], [k * 80, 96 + w * k * 4], [k * 80 - 21, 84 + w * k * 4]], CK, 2.4, null, '#39466f'); for (const z of [-7, 7]) line(c, [[k * 80 + z, 82 + w * k * 4], [k * 80 + z, 91 + w * k * 4]], 1.8, '#5b6a98'); }
  c.translate(0, -2); c.scale(.86, .86); catHead(c, o); c.restore();
}
