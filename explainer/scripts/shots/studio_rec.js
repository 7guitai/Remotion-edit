// Remotion Studio で動画を再生しているところを録画する: node scripts/shots/studio_rec.js <秒> <出力フォルダ>
// 最後の行に {"video": 録画ファイル, "play": 再生を始めた秒} を出す
const {chromium} = require('playwright');
(async () => {
  const sec = Number(process.argv[2] || 8);
  const dir = process.argv[3] || '/tmp/rec';
  const b = await chromium.launch();
  const ctx = await b.newContext({viewport: {width: 1600, height: 900}, recordVideo: {dir, size: {width: 1600, height: 900}}});
  const t0 = Date.now();
  const p = await ctx.newPage();
  await p.goto('http://localhost:' + (process.env.STUDIO_PORT || 3123) + '/Episode', {waitUntil: 'networkidle'});
  await p.waitForTimeout(8000);
  await p.mouse.click(1000, 300);
  await p.waitForTimeout(500);
  await p.keyboard.press('Space');
  const play = (Date.now() - t0) / 1000;
  await p.waitForTimeout(sec * 1000 + 500);
  await p.keyboard.press('Space');
  const v = p.video();
  await ctx.close();
  const path = await v.path();
  await b.close();
  console.log(JSON.stringify({video: path, play}));
})();
