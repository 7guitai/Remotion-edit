// HTML を開いてスクショを撮り、[data-anchor] 要素の位置（0〜1）を返す
// node scripts/shots/snap.js jobs.json   jobs = [{html, out, w, h}]
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({deviceScaleFactor: 2, viewport: {width: 1170, height: 640}});
  const result = {};
  for (const j of jobs) {
    await page.setViewportSize({width: j.w, height: j.h});
    await page.goto('file://' + j.html);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({path: j.out});
    result[j.key] = await page.evaluate(([W, H]) => {
      const o = {};
      document.querySelectorAll('[data-anchor]').forEach((el) => {
        const name = el.getAttribute('data-anchor');
        const r = el.getBoundingClientRect();
        const x0 = Math.max(0, r.left), y0 = Math.max(0, r.top), x1 = Math.min(W, r.right), y1 = Math.min(H, r.bottom);
        const prev = o[name];
        const box = [x0 / W, y0 / H, (x1 - x0) / W, (y1 - y0) / H];
        if (prev) {
          const a0 = Math.min(prev[0], box[0]), b0 = Math.min(prev[1], box[1]);
          const a1 = Math.max(prev[0] + prev[2], box[0] + box[2]), b1 = Math.max(prev[1] + prev[3], box[1] + box[3]);
          o[name] = [a0, b0, a1 - a0, b1 - b0];
        } else o[name] = box;
      });
      return o;
    }, [j.w, j.h]);
  }
  await browser.close();
  process.stdout.write(JSON.stringify(result));
})();
