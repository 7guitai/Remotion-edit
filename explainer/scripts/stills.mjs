// 確認用: 指定フレームの静止画をまとめて書き出す（バンドルは1回だけ）
// node scripts/stills.mjs ep01 100,500,900 [outdir]
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';
const [id, list, outdir = 'out/stills'] = process.argv.slice(2);
const chrome = process.env.REMOTION_CHROME ?? '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const inputProps = {id, tl: null};
const composition = await selectComposition({serveUrl, id: 'Episode', inputProps, browserExecutable: chrome});
fs.mkdirSync(outdir, {recursive: true});
for (const f of list.split(',').map(Number)) {
  const out = path.join(outdir, `${id}-${String(f).padStart(5, '0')}.jpg`);
  await renderStill({serveUrl, composition, frame: f, output: out, inputProps, imageFormat: 'jpeg', jpegQuality: 80, browserExecutable: chrome, scale: 0.5});
  console.log(out);
}
