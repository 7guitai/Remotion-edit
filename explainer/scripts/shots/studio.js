// Remotion Studio（npx remotion studio --port=3123）の実際の画面を撮る: node scripts/shots/studio.js <秒> <出力png>
const {chromium} = require('playwright');
(async () => {
  const sec = Number(process.argv[2] || 20);
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1600, height: 900}, deviceScaleFactor: 1.5});
  await p.goto('http://localhost:' + (process.env.STUDIO_PORT || 3123) + '/Episode', {waitUntil: 'networkidle'});
  await p.waitForTimeout(6000);
  await p.mouse.click(1000, 300);
  for (let i = 0; i < sec; i++) { await p.keyboard.press('Shift+ArrowRight'); await p.waitForTimeout(60); }
  await p.waitForTimeout(4000);
  await p.screenshot({path: process.argv[3] || '/tmp/studio1.png'});
  await b.close();
})();
