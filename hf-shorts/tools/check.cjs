// node check.cjs <フォルダ> [--quiet]   字幕の1ページごとに静止画を撮って out/sheet-*.jpg に並べ、機械で分かる間違いを探す
// node check.cjs <フォルダ> 秒 秒 …      指定した秒だけを out/look.jpg に並べる
const { chromium } = require("../../chokotto/tools/pw.cjs"), http = require("http"), fs = require("fs"), path = require("path");
const TYPE = { ".css": "text/css", ".js": "text/javascript", ".html": "text/html", ".png": "image/png", ".jpg": "image/jpeg" };
(async () => {
  const [, , dir, ...rest] = process.argv, quiet = rest.includes("--quiet"), secs = rest.map(Number).filter((x) => !isNaN(x)), root = path.resolve(dir, "build"), out = path.resolve(dir, "out");
  fs.mkdirSync(out, { recursive: true });
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0])); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": TYPE[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0);
  const b = await chromium.launch().catch(() => chromium.launch({ executablePath: process.env.REMOTION_BROWSER })), pg = await b.newPage({ viewport: { width: 1080, height: 1920 } }), bad = new Set();
  pg.on("pageerror", (e) => bad.add("エラー: " + e.message));
  await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
  await pg.waitForFunction(() => !!(window.__timelines && window.__timelines.main), null, { timeout: 60000 }).catch(() => { [...bad].forEach((x) => console.log(x)); console.log("画面を組み立てられません"); process.exit(1); });
  const res = await pg.evaluate((secs) => {
    const bad = [], times = [];
    L.forEach((l, i) => {
      l.pages.forEach(([str, at], k) => {
        const next = l.pages[k + 1], rows = str.split("\n");
        for (const a of [at, next ? next[1] : -1]) if (a >= TM[i].pauses.length) return bad.push(`${i}行目: 息継ぎの番号 ${a} がない（0〜${TM[i].pauses.length - 1}）`);
        if (rows.length > 2) bad.push(`${i}行目: 字幕が3行以上「${str}」`);
        rows.forEach((r) => { if (width(r, 66) > W - 80) bad.push(`${i}行目: 字幕が長くてはみ出す「${r}」`); });
        times.push([i, k, (next ? p(i, next[1]) : i + 1 < L.length ? s(i + 1) : TOTAL) - 0.14]);
      });
    });
    if (CUTS.some((c, i) => i && !(c[0] > CUTS[i - 1][0]))) bad.push("CUTS の開始秒が順番になっていない");
    CUTS.forEach((c, i) => { const len = (CUTS[i + 1] ? CUTS[i + 1][0] : TOTAL) - c[0]; if (len > 12) bad.push(`場面 ${c[1].name} が ${len.toFixed(1)}秒続く（12秒以内に分ける）`); });
    // 描いた文字の大きさ・はみ出し・読み込めていない字を調べる
    const seen = new Set(), pair = new Set(); let boxes = []; const org = g.fillText.bind(g); let now = 0;
    g.fillText = (str, x, y) => {
      const m = g.getTransform(), w = g.measureText(str).width, al = g.textAlign, l = (al === "center" ? x - w / 2 : al === "right" ? x - w : x) * m.a + m.e, r = l + w * m.a, size = parseFloat(g.font.match(/(\d+(\.\d+)?)px/)[1]) * m.a, key = str + Math.round(size);
      if (str.trim() && g.globalAlpha > 0.05 && !seen.has(key)) {
        const say = (x) => { seen.add(key); bad.push(`${now.toFixed(1)}秒: ${x}「${str}」`); };
        if (size < 39.5) say(`字が小さい（${size.toFixed(0)}px、下限40）`);
        else if (l < 16 || r > W - 16) say(`横にはみ出す（${l.toFixed(0)}〜${r.toFixed(0)}）`);
        else if (!document.fonts.check(g.font, str)) say("フォントに読み込めていない字がある。場面の関数の中に直接書くか EXTRA に足す");
      }
      const b = y * m.d + m.f; // 舞台の中の字どうしの重なり
      if (str.trim() && g.globalAlpha > 0.05 && b > 230 && b < 1226) {
        for (const q of boxes) {
          const ox = Math.min(r, q.r) - Math.max(l, q.l), oy = Math.min(b, q.b) - Math.max(b - size * 0.74, q.b - q.size * 0.74), key2 = q.str + "/" + str;
          if (q.str !== str && ox > 8 && oy > 8 && !pair.has(key2)) { pair.add(key2); bad.push(`${now.toFixed(1)}秒: 字が重なる「${q.str}」と「${str}」`); }
        }
        boxes.push({ str, l, r, b, size });
      }
      org(str, x, y);
    };
    const shots = secs.length ? secs.map((t) => ["", "", t]) : times, sheets = [], cw = 300, ch = 533, cols = 6, per = 18, cv = document.getElementById("c");
    for (let n = 0; n < shots.length; n += per) {
      const part = shots.slice(n, n + per), o = document.createElement("canvas"); o.width = cw * cols; o.height = (ch + 30) * Math.ceil(part.length / cols); const x = o.getContext("2d"); x.fillStyle = "#fff"; x.fillRect(0, 0, o.width, o.height);
      part.forEach(([i, k, t], j) => { now = t; boxes = []; draw(t); const X = (j % cols) * cw, Y = Math.floor(j / cols) * (ch + 30); x.drawImage(cv, X, Y + 30, cw - 6, ch - 4); x.fillStyle = "#000"; x.font = "22px sans-serif"; x.fillText(`${t.toFixed(1)}秒 ${i === "" ? "" : `${i}行目-${k}`}`, X + 4, Y + 23); });
      sheets.push(o.toDataURL("image/jpeg", 0.9));
    }
    return { bad, sheets, total: TOTAL };
  }, secs);
  res.bad.forEach((x) => bad.add(x));
  if (!quiet) { for (const f of fs.readdirSync(out)) if (/^sheet-\d+\.jpg$/.test(f) && !secs.length) fs.unlinkSync(path.join(out, f)); res.sheets.forEach((u, i) => { const f = path.join(out, secs.length ? (i ? `look-${i}.jpg` : "look.jpg") : `sheet-${i}.jpg`); fs.writeFileSync(f, Buffer.from(u.split(",")[1], "base64")); console.log("見る: " + path.relative(process.cwd(), f)); }); console.log(`全体 ${res.total.toFixed(1)}秒`); }
  [...bad].forEach((x) => console.log("直す: " + x)); if (!bad.size) console.log("自動の検査: 問題なし");
  await b.close(); srv.close(); process.exit(bad.size ? 1 : 0);
})();
