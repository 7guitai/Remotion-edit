// node shot.cjs <フォルダ> <出力.jpg> <列> 秒 秒 …  指定した秒のコマを1枚に並べる
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
(async () => {
  const [, , dir, out, cols, ...ts] = process.argv, root = path.resolve(dir, "build");
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": { ".css": "text/css", ".js": "text/javascript", ".html": "text/html", ".png": "image/png" }[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0);
  const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on("pageerror", (e) => console.log("ERR", e.message));
  await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html`); await pg.waitForFunction(() => !!(window.__timelines && window.__timelines.main), null, { timeout: 20000 });
  const url = await pg.evaluate(([ts, cols]) => { const w = 400, h = 711, o = document.createElement("canvas"); o.width = w * cols; o.height = h * Math.ceil(ts.length / cols); const x = o.getContext("2d"), c = document.getElementById("c"); ts.forEach((t, i) => { draw(t); x.drawImage(c, (i % cols) * w, Math.floor(i / cols) * h, w, h); }); return o.toDataURL("image/jpeg", 0.9); }, [ts.map(Number), +cols]);
  fs.writeFileSync(out, Buffer.from(url.split(",")[1], "base64")); await b.close(); srv.close();
})();
